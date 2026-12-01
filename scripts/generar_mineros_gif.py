"""
Genera un GIF animado con dos mineros en silueta picando roca, con fondo
transparente y los colores del dashboard (cobre sobre grafito).

Uso:
    python scripts/generar_mineros_gif.py

Salida: powerbi/animaciones/mineros.gif
En Power BI: Insertar > Imagen > mineros.gif (el visual Imagen reproduce GIF).
"""

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "powerbi" / "animaciones" / "mineros.gif"

ANCHO, ALTO = 480, 240          # tamaño final del GIF
SS = 4                          # supermuestreo para bordes suaves
FONDO = (14, 20, 24)            # mismo grafito del fondo del dashboard
COBRE = (201, 138, 82, 255)
COBRE_CLARO = (240, 178, 122, 255)
LAMPARA = (255, 241, 201, 255)
CHISPA = (255, 214, 150, 255)
N_CUADROS = 16


def s(v):
    return int(round(v * SS))


def linea(d, p1, p2, ancho, color):
    d.line([p1, p2], fill=color, width=s(ancho))
    r = s(ancho) / 2
    for x, y in (p1, p2):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def polar(origen, largo, angulo_grados, mira):
    a = math.radians(angulo_grados)
    return (origen[0] + mira * s(largo) * math.cos(a), origen[1] + s(largo) * math.sin(a))


def angulo_golpe(t):
    """t en [0,1): sube despacio (0..0.7) y baja rápido (0.7..1)."""
    arriba, abajo = -115, 38
    if t < 0.7:
        u = t / 0.7
        u = u * u * (3 - 2 * u)
        return abajo + (arriba - abajo) * u
    u = (t - 0.7) / 0.3
    return arriba + (abajo - arriba) * (u ** 1.6)


def minero(capa, base_x, suelo, mira, t):
    d = ImageDraw.Draw(capa)
    cadera = (base_x, suelo - s(46))
    # piernas en posición de trabajo
    linea(d, cadera, (base_x - mira * s(14), suelo), 9, COBRE)
    linea(d, cadera, (base_x + mira * s(16), suelo), 9, COBRE)
    # botas
    for px in (base_x - mira * s(14), base_x + mira * s(16)):
        d.rounded_rectangle([px - s(7), suelo - s(6), px + s(9), suelo], radius=s(3), fill=COBRE)
    # torso inclinado hacia la roca
    hombro = (base_x + mira * s(10), suelo - s(88))
    linea(d, cadera, hombro, 17, COBRE)
    # cabeza y casco
    cabeza = (hombro[0] + mira * s(7), hombro[1] - s(15))
    r = s(9)
    d.ellipse([cabeza[0] - r, cabeza[1] - r, cabeza[0] + r, cabeza[1] + r], fill=COBRE)
    rc = s(11.5)
    d.pieslice([cabeza[0] - rc, cabeza[1] - rc - s(3), cabeza[0] + rc, cabeza[1] + rc - s(3)], 180, 360, fill=COBRE_CLARO)
    linea(d, (cabeza[0] - mira * s(12), cabeza[1] - s(3)), (cabeza[0] + mira * s(15), cabeza[1] - s(3)), 3, COBRE_CLARO)
    lam = (cabeza[0] + mira * s(10), cabeza[1] - s(8))
    rl = s(3.2)
    d.ellipse([lam[0] - rl, lam[1] - rl, lam[0] + rl, lam[1] + rl], fill=LAMPARA)

    # brazos y pico
    ang = angulo_golpe(t)
    manos = polar(hombro, 30, ang, mira)
    codo = polar(hombro, 16, ang + 35, mira)
    linea(d, hombro, codo, 7, COBRE)
    linea(d, codo, manos, 7, COBRE)
    punta = polar(manos, 40, ang, mira)
    linea(d, polar(manos, -8, ang, mira), punta, 4, COBRE_CLARO)
    perp = ang + 90
    c1 = polar(punta, 16, perp, mira)
    c2 = polar(punta, -16, perp, mira)
    medio = polar(punta, 5, ang, mira)
    d.line([c1, medio, c2], fill=COBRE_CLARO, width=s(5), joint="curve")
    return lam, ang


def roca(capa, x, suelo, mira):
    d = ImageDraw.Draw(capa)
    pts = [(-4, 0), (2, -14), (14, -22), (30, -18), (40, -6), (44, 0)]
    d.polygon([(x + mira * s(px), suelo + s(py)) for px, py in pts], fill=(120, 84, 52, 255))
    d.line([(x + mira * s(12), suelo - s(12)), (x + mira * s(26), suelo - s(8))], fill=(150, 104, 64, 255), width=s(2))


def particulas(capa, x, suelo, mira, fuerza, semilla):
    if fuerza <= 0:
        return
    d = ImageDraw.Draw(capa)
    for i in range(7):
        ang = math.radians(-150 + i * 22 + semilla * 7)
        dist = s(8 + 26 * fuerza + (i % 3) * 5)
        cx = x + mira * dist * math.cos(ang) * -1
        cy = suelo - s(18) + dist * math.sin(ang)
        rr = s(1.6 if i % 2 else 2.4)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=CHISPA if i % 2 else (190, 140, 90, 255))


def cuadro(k):
    W, H = s(ANCHO), s(ALTO)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    suelo = s(205)

    # banco del tajo (como el del encabezado)
    banco = [(0, s(225)), (s(40), s(225)), (s(40), suelo), (s(440), suelo), (s(440), s(225)), (s(480), s(225))]
    d.line(banco, fill=(224, 160, 106, 150), width=s(1.6))

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    for i, (x, mira, fase) in enumerate([(s(150), 1, 0.0), (s(330), -1, 0.5)]):
        t = ((k / N_CUADROS) + fase) % 1.0
        roca(capa, x + mira * s(62), suelo, mira)
        lam, ang = minero(capa, x, suelo, mira, t)
        # halo de la lámpara
        rg = s(10)
        gd.ellipse([lam[0] - rg, lam[1] - rg, lam[0] + rg, lam[1] + rg], fill=(255, 220, 160, 110))
        # chispas justo después del golpe
        if t >= 0.93 or t < 0.12:
            u = (t - 0.93) if t >= 0.93 else (t + 0.07)
            particulas(capa, x + mira * s(78), suelo, mira, u / 0.19, i)

    glow = glow.filter(ImageFilter.GaussianBlur(s(6)))
    capa = Image.alpha_composite(glow, capa)
    capa = capa.resize((ANCHO, ALTO), Image.LANCZOS)

    # mezcla con el grafito del fondo y deja transparente lo que no tiene dibujo
    base = Image.new("RGBA", (ANCHO, ALTO), FONDO + (255,))
    mezcla = Image.alpha_composite(base, capa).convert("RGB")
    alfa = capa.getchannel("A")
    pal = mezcla.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    pal.putpalette(pal.getpalette()[: 255 * 3] + list(FONDO))
    transp = 255
    datos = list(pal.get_flattened_data())
    a = list(alfa.get_flattened_data())
    pal.putdata([transp if a[i] < 24 else v for i, v in enumerate(datos)])
    pal.info["transparency"] = transp
    return pal


def main():
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    cuadros = [cuadro(k) for k in range(N_CUADROS)]
    cuadros[0].save(
        SALIDA, save_all=True, append_images=cuadros[1:], duration=70, loop=0,
        transparency=255, disposal=2, optimize=False,
    )
    print("ok", SALIDA.relative_to(RAIZ), SALIDA.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
