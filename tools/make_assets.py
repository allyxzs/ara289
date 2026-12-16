#!/usr/bin/env python3
"""Gera print.png e demo.gif (PIL) refletindo a UI roxo vidro do
ARA 289: cartão de identidade translúcido e anéis por canal."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

BG = (23, 17, 38)
ROXO = (183, 156, 255)
ROXO_ESC = (109, 59, 209)
CREME = (239, 234, 255)
MUDO = (157, 143, 196)
CARTAO = (42, 33, 64)

CANAIS = [("rede social", 100), ("portfólio", 72),
          ("newsletter", 25), ("comunidade", 92)]


def fonte(tamanho, bold=False):
    return ImageFont.truetype(FONTE_B if bold else FONTE, tamanho)


def desenhar(progresso=1.0, consistencia=None):
    img = Image.new("RGB", (1200, 750), BG)
    d = ImageDraw.Draw(img, "RGBA")
    d.ellipse([-260, -320, 520, 300], fill=(61, 32, 112, 130))
    d.ellipse([820, 420, 1420, 980], fill=(36, 16, 71, 130))
    d.text((48, 38), "ARA 289", font=fonte(38, True), fill=ROXO)
    d.text((252, 38), "· Identidade Digital", font=fonte(38, True), fill=CREME)
    d.text((48, 88), "Nomes, avatares e presença consistente — 127.0.0.1:2890",
           font=fonte(20), fill=MUDO)
    d.rounded_rectangle([900, 40, 1152, 92], 26, fill=(255, 255, 255, 16),
                        outline=(183, 156, 255, 110), width=2)
    d.rounded_rectangle([910, 48, 1012, 84], 18, fill=ROXO)
    d.text((932, 55), "Canais", font=fonte(18, True), fill=(23, 11, 51))
    d.text((1034, 55), "Conferir", font=fonte(18), fill=CREME)
    # cartão de identidade de vidro
    camada = Image.new("RGBA", (430, 520), (0, 0, 0, 0))
    dc = ImageDraw.Draw(camada)
    for i in range(430):
        t = i / 430
        cor = (int(150 + 60 * t), int(115 + 55 * t), 255, 120)
        dc.line([(i, 0), (i - 160, 520)], fill=cor, width=2)
    mascara = Image.new("L", (430, 520), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([2, 2, 428, 518], 30, fill=255)
    img.paste(camada, (48, 150), mascara)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([48, 150, 478, 670], 30, outline=(214, 196, 255, 180), width=2)
    d.polygon([(300, 150), (430, 150), (250, 670), (120, 670)],
              fill=(255, 255, 255, 26))
    d.rounded_rectangle([82, 186, 180, 284], 28, fill=(214, 196, 255))
    d.text((131, 235), "LP", font=fonte(40, True), fill=(23, 11, 51), anchor="mm")
    d.text((82, 312), "Luna Prado", font=fonte(36, True), fill=CREME)
    d.text((82, 356), "@lunaprado.design", font=fonte(22), fill=(205, 184, 255))
    d.text((82, 398), "designer editorial e ilustradora", font=fonte(19), fill=CREME)
    d.text((82, 426), "em São Paulo", font=fonte(19), fill=CREME)
    d.rounded_rectangle([82, 466, 252, 502], 18, fill=(183, 156, 255, 50),
                        outline=(183, 156, 255, 130), width=1)
    d.text((98, 473), "avatar: v3", font=fonte(16), fill=CREME)
    d.rounded_rectangle([264, 466, 404, 502], 18, fill=(183, 156, 255, 50),
                        outline=(183, 156, 255, 130), width=1)
    d.text((280, 473), "cor: #7c4dff", font=fonte(16), fill=CREME)
    valor = 72 if consistencia is None else round(consistencia)
    d.text((82, 528), str(valor), font=fonte(72, True), fill=ROXO)
    d.text((196, 566), "Quase lá · 4 canais", font=fonte(20), fill=CREME)
    # grade de canais com anéis
    posicoes = [(512, 150), (846, 150), (512, 420), (846, 420)]
    for (nome, nota), (x, y) in zip(CANAIS, posicoes):
        d.rounded_rectangle([x, y, x + 306, y + 240], 24, fill=CARTAO,
                            outline=(183, 156, 255, 90), width=2)
        cx, cy, r = x + 64, y + 78, 42
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(58, 46, 92), width=10)
        fim = -90 + 360 * (nota / 100) * progresso
        d.arc([cx - r, cy - r, cx + r, cy + r], -90, fim, fill=ROXO, width=10)
        d.text((cx, cy), str(round(nota * progresso)), font=fonte(24, True),
               fill=CREME, anchor="mm")
        d.text((x + 128, y + 44), nome, font=fonte(22, True), fill=CREME)
        d.text((x + 128, y + 78), "fictício", font=fonte(16), fill=MUDO)
        if nota >= 85:
            d.text((x + 26, y + 160), "✓ alinhado ao cartão", font=fonte(17),
                   fill=(159, 232, 193))
        else:
            d.text((x + 26, y + 150), "⚠ divergências a corrigir",
                   font=fonte(17), fill=(255, 180, 162))
            d.rounded_rectangle([x + 26, y + 192, x + 280, y + 208], 8,
                                fill=(58, 46, 92))
            largura = int(254 * nota / 100 * progresso)
            if largura > 16:
                d.rounded_rectangle([x + 26, y + 192, x + 26 + largura, y + 208],
                                    8, fill=ROXO_ESC)
    return img


def main():
    assets = os.path.join(RAIZ, "assets")
    os.makedirs(assets, exist_ok=True)
    desenhar().save(os.path.join(assets, "print.png"))
    quadros = []
    for i in range(18):
        p = (i + 1) / 18
        suave = 1 - (1 - p) ** 3
        quadros.append(desenhar(suave, consistencia=72 * suave)
                       .resize((800, 500)))
    quadros[0].save(os.path.join(assets, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=110, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
