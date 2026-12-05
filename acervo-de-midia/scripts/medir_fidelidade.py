#!/usr/bin/env python3
"""Mede se uma imagem ampliada INVENTOU ou APAGOU detalhe em relação à original.

  uv run --with numpy --with pillow medir_fidelidade.py original.jpg ampliada.png [--mapa mapa.png] [--json]

Como mede: a ampliada é REDUZIDA (média por área) ao tamanho da original, a única verdade disponível.
Nas duas, calcula a energia de alta frequência (laplaciano) em janelas locais e divide uma pela outra.
Detalhe legítimo, coerente com a fonte, some na redução; o que muda a imagem na escala da fonte, não.
Se o ampliador afiou a imagem inteira, a razão é dividida pela mediana para essa nitidez geral não
contar; alisamento geral NÃO é descontado (é pele plástica).
  inventado = janelas com razão acima de --lim-inventado (padrão 1,8): textura que a original não tinha
              (pinta, mancha, fio, letra nova);
  apagado   = janelas com razão abaixo de --lim-apagado (padrão 0,45) onde a original TINHA textura
              (sarda, cicatriz, ruga sumida; pele plástica). Tirar ruído/JPEG forte também cai aqui.
  textura_global = mediana da razão: < 0,75 a imagem inteira foi alisada; > 1,6 afiada demais (halo?).
Dá ainda o PSNR da ampliada reduzida contra a original (queda grande = conteúdo mudou) e a diferença
de luminância média (relumiou?). Detalhe fino demais para existir na escala da fonte (poro de 1 px
da fonte) não é medível aqui: fica para o olho a 100%.
Testado em 2026-12-02 com pares sintéticos (fiel, nítida, afiada, suave, 60 pintas, borrão local,
alisamento geral): só os três últimos acusam.

Os limiares são ponto de partida: calibre com 10-20 pares olhados a 100%. Medida aponta ONDE olhar;
não aprova nem reprova sozinha, e não mede identidade facial (isso é o FaceNet da auditoria de rosto).
Método e gate: references/aprimoramento-fiel.md. Texto e código nossos (2026-12-02).
"""
import argparse
import json
import sys

sys.dont_write_bytecode = True

try:
    import numpy as np
    from PIL import Image
except ImportError:
    sys.exit("precisa de numpy e Pillow: uv run --with numpy --with pillow medir_fidelidade.py ...")


def cinza(img):
    return np.asarray(img.convert("L"), dtype=np.float32)


def alta_frequencia(a):
    """Módulo do laplaciano 4-vizinhos: o que resta é textura e borda fina."""
    p = np.pad(a, 1, mode="edge")
    lap = 4 * p[1:-1, 1:-1] - p[:-2, 1:-1] - p[2:, 1:-1] - p[1:-1, :-2] - p[1:-1, 2:]
    return np.abs(lap)


def media_janela(a, raio):
    """Média em janela quadrada (2*raio+1) por imagem integral; mesmo tamanho da entrada."""
    k = 2 * raio + 1
    p = np.pad(a, raio, mode="edge").astype(np.float64)
    s = np.zeros((p.shape[0] + 1, p.shape[1] + 1))
    s[1:, 1:] = p.cumsum(0).cumsum(1)
    return ((s[k:, k:] - s[:-k, k:] - s[k:, :-k] + s[:-k, :-k]) / (k * k)).astype(np.float32)


def psnr(a, b):
    mse = float(np.mean((a - b) ** 2))
    return float("inf") if mse == 0 else round(10 * np.log10(255.0 ** 2 / mse), 2)


def medir(orig_img, res_img, raio, lim_inv, lim_apag, lado_max):
    base = orig_img.convert("RGB")
    if lado_max and max(base.size) > lado_max:  # original enorme: trabalha menor, proporção mantida
        f = lado_max / max(base.size)
        base = base.resize((round(base.width * f), round(base.height * f)), Image.LANCZOS)
    res = res_img.convert("RGB").resize(base.size, Image.BOX)
    g_res, g_base = cinza(res), cinza(base)

    e_res = media_janela(alta_frequencia(g_res), raio)
    e_base = media_janela(alta_frequencia(g_base), raio)
    c = float(np.percentile(e_base, 50)) * 0.25 + 1.0  # amortece regiões lisas (céu, fundo chapado)
    razao = (e_res + c) / (e_base + c)
    global_ = float(np.median(razao))  # >1 ampliador afiou tudo; <1 alisou tudo (pele plástica geral)
    razao /= max(global_, 1.0)  # afiar por igual é trabalho do ampliador; alisar por igual não se perdoa

    com_textura = e_base > np.percentile(e_base, 50)
    inventado = razao > lim_inv
    apagado = (razao < lim_apag) & com_textura
    return {
        "tamanho_trabalho": list(base.size),
        "inventado_fracao": round(float(inventado.mean()), 4),
        "apagado_fracao": round(float(apagado.mean()), 4),
        "apagado_fracao_da_textura": round(float(apagado.sum() / max(com_textura.sum(), 1)), 4),
        "textura_global": round(global_, 3),
        "psnr_vs_original": psnr(g_res, g_base),
        "dif_luminancia_media": round(float(g_res.mean() - g_base.mean()), 2),
    }, res, inventado, apagado


def salvar_mapa(res, inventado, apagado, caminho):
    """Ampliada reduzida, apagada a 45%; inventado em vermelho, apagado em azul; mínimo 1024 px de lado."""
    fundo = np.asarray(res.convert("L"), dtype=np.float32)[..., None].repeat(3, axis=2) * 0.45
    fundo[inventado] = [235, 40, 40]
    fundo[apagado] = [40, 110, 255]
    mapa = Image.fromarray(fundo.clip(0, 255).astype(np.uint8))
    if max(mapa.size) < 1024:
        f = 1024 / max(mapa.size)
        mapa = mapa.resize((round(mapa.width * f), round(mapa.height * f)), Image.NEAREST)
    mapa.save(caminho)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("original")
    ap.add_argument("ampliada")
    ap.add_argument("--mapa", help="PNG com inventado (vermelho) e apagado (azul) sobre a ampliada")
    ap.add_argument("--raio", type=int, default=3, help="raio da janela local, em px da original (padrão 3)")
    ap.add_argument("--lim-inventado", type=float, default=1.8)
    ap.add_argument("--lim-apagado", type=float, default=0.45)
    ap.add_argument("--lado-max", type=int, default=2048, help="reduz originais maiores antes de medir (0 = não)")
    ap.add_argument("--alerta-inventado", type=float, default=0.002,
                    help="fração da imagem que pede olhar a 100%% (padrão 0,002: poucas pintas num rosto já passam)")
    ap.add_argument("--alerta-apagado", type=float, default=0.02,
                    help="fração da área com textura que pede olhar (padrão 0,02; tirar ruído forte também conta)")
    ap.add_argument("--json", action="store_true", help="só o JSON na saída")
    a = ap.parse_args()

    orig, res = Image.open(a.original), Image.open(a.ampliada)
    r, res_t, inv, apg = medir(orig, res, a.raio, a.lim_inventado, a.lim_apagado, a.lado_max)
    r.update({"original": a.original, "ampliada": a.ampliada,
              "tamanho_original": list(orig.size), "tamanho_ampliada": list(res.size),
              "limiares": {"inventado": a.lim_inventado, "apagado": a.lim_apagado, "raio": a.raio}})
    avisos = []
    if r["inventado_fracao"] > a.alerta_inventado:
        avisos.append("textura inventada acima do alerta: olhe a 100% as áreas vermelhas do mapa")
    if r["apagado_fracao_da_textura"] > a.alerta_apagado:
        avisos.append("textura apagada acima do alerta: olhe a 100% as áreas azuis (pele plástica?)")
    if r["textura_global"] < 0.75:
        avisos.append("a imagem inteira perdeu textura (suavização geral, pele plástica?)")
    elif r["textura_global"] > 1.6:
        avisos.append("nitidez geral exagerada: procure halo e contorno duplo")
    if abs(r["dif_luminancia_media"]) > 6:
        avisos.append("luminância média mudou: o ampliador pode ter reluminado")
    proporcao_o, proporcao_r = orig.width / orig.height, res.width / res.height
    if abs(proporcao_o - proporcao_r) > 0.01:
        avisos.append(f"proporção mudou ({proporcao_o:.3f} → {proporcao_r:.3f}): recorte ou esticamento")
    r["avisos"] = avisos
    if a.mapa:
        salvar_mapa(res_t, inv, apg, a.mapa)
        r["mapa"] = a.mapa

    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
        return
    print(f"{a.original} {orig.size[0]}x{orig.size[1]} → {a.ampliada} {res.size[0]}x{res.size[1]}")
    print(f"Inventado: {r['inventado_fracao']:.2%} da imagem · Apagado: {r['apagado_fracao_da_textura']:.2%} da área com textura")
    print(f"Textura geral: {r['textura_global']}× a da original (1 = igual)")
    print(f"PSNR da ampliada reduzida contra a original: {r['psnr_vs_original']} dB · Δ luminância: {r['dif_luminancia_media']}")
    for av in avisos:
        print("AVISO:", av)
    if not avisos:
        print("Sem alerta medido. Isso não dispensa olhar olhos, boca, cabelo e texto a 100%.")
    if a.mapa:
        print("Mapa:", a.mapa)


if __name__ == "__main__":
    main()
