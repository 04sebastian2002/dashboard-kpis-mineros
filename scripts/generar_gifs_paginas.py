"""
Genera un GIF animado por página del dashboard, con el mismo estilo de
mineros.gif: siluetas cobre sobre fondo transparente (480 x 240).

    mercado.gif     lingotes de cobre, oro y plata con un brillo que los recorre
    produccion.gif  faja transportadora llevando mineral a la cancha
    equipos.gif     camión minero avanzando, con ruedas girando y polvo
    costos.gif      moneda girando sobre pilas de monedas
    seguridad.gif   supervisor marcando un check y baliza encendida
    peru.gif        globo terráqueo girando y el mapa del Perú con la mina

Uso:
    python scripts/generar_gifs_paginas.py
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
CARPETA = RAIZ / "powerbi" / "animaciones"

ANCHO, ALTO = 480, 240
SS = 4
FONDO = (14, 20, 24)

COBRE = (201, 138, 82, 255)
COBRE_CLARO = (240, 178, 122, 255)
COBRE_OSCURO = (120, 84, 52, 255)
PLATA = (176, 188, 198, 255)
ORO = (214, 168, 52, 255)
AMBAR = (242, 193, 78, 255)
LUZ = (255, 241, 201, 255)
LINEA_SUELO = (224, 160, 106, 150)


def s(v):
    return v * SS


def P(x, y):
    return (s(x), s(y))


def con_alfa(color, a):
    return color[:3] + (int(max(0, min(255, a))),)


def nueva_capa():
    return Image.new("RGBA", (s(ANCHO), s(ALTO)), (0, 0, 0, 0))


def linea(d, p1, p2, ancho, color):
    d.line([p1, p2], fill=color, width=int(s(ancho)))
    r = s(ancho) / 2
    for x, y in (p1, p2):
        d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def circulo(d, c, r, **kw):
    d.ellipse([c[0] - s(r), c[1] - s(r), c[0] + s(r), c[1] + s(r)], **kw)


def suelo(d, y=222):
    d.line([P(0, y), P(ANCHO, y)], fill=LINEA_SUELO, width=int(s(1.6)))


def fuente(tam):
    for nombre in ("DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"):
        try:
            return ImageFont.truetype(nombre, int(s(tam)))
        except OSError:
            continue
    return ImageFont.load_default()


def a_gif(capa):
    """Reduce, mezcla con el grafito y deja transparente lo que no tiene dibujo."""
    capa = capa.resize((ANCHO, ALTO), Image.LANCZOS)
    base = Image.new("RGBA", (ANCHO, ALTO), FONDO + (255,))
    mezcla = Image.alpha_composite(base, capa).convert("RGB")
    pal = mezcla.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    paleta = pal.getpalette()[: 255 * 3]
    paleta += [0] * (255 * 3 - len(paleta)) + list(FONDO)
    pal.putpalette(paleta)
    transparente = Image.new("P", (ANCHO, ALTO), 255)
    mascara = capa.getchannel("A").point(lambda a: 255 if a >= 24 else 0)
    transparente.paste(pal, (0, 0), mascara)
    transparente.putpalette(paleta)
    transparente.info["transparency"] = 255
    return transparente


def guardar(nombre, cuadros, ms):
    CARPETA.mkdir(parents=True, exist_ok=True)
    ruta = CARPETA / f"{nombre}.gif"
    cuadros[0].save(ruta, save_all=True, append_images=cuadros[1:], duration=ms,
                    loop=0, transparency=255, disposal=2, optimize=False)
    print("ok", ruta.relative_to(RAIZ), ruta.stat().st_size // 1024, "KB")


def resplandor(capa, radio):
    return capa.filter(ImageFilter.GaussianBlur(s(radio)))


def destello(d, c, tam, color):
    """Estrella de 4 puntas."""
    x, y = c
    t, f = s(tam), s(tam) * 0.22
    d.polygon([(x, y - t), (x + f, y - f), (x + t, y), (x + f, y + f),
               (x, y + t), (x - f, y + f), (x - t, y), (x - f, y - f)], fill=color)


# ------------------------------------------------------------------ mercado
def mercado():
    n = 28
    lingotes = [  # centro x, base y, color
        (172, 206, PLATA), (308, 206, COBRE), (240, 156, ORO),
    ]
    rnd = random.Random(7)
    chispas = [(rnd.uniform(110, 370), rnd.uniform(70, 190), rnd.randrange(n), rnd.uniform(4, 7)) for _ in range(6)]
    cuadros = []
    for k in range(n):
        capa = nueva_capa()
        d = ImageDraw.Draw(capa)
        suelo(d, 214)
        mascara = Image.new("L", capa.size, 0)
        md = ImageDraw.Draw(mascara)
        for cx, by, color in lingotes:
            ab, ar, h = 66, 50, 44
            cuerpo = [P(cx - ab, by), P(cx + ab, by), P(cx + ar, by - h), P(cx - ar, by - h)]
            d.polygon(cuerpo, fill=color)
            claro = tuple(min(255, c + 38) for c in color[:3]) + (255,)
            tapa = [P(cx - ar, by - h), P(cx + ar, by - h), P(cx + ar - 8, by - h - 9), P(cx - ar + 8, by - h - 9)]
            d.polygon(tapa, fill=claro)
            oscuro = tuple(max(0, c - 45) for c in color[:3]) + (255,)
            d.line([P(cx - ab, by), P(cx + ab, by)], fill=oscuro, width=int(s(3)))
            md.polygon(cuerpo, fill=255)
            md.polygon(tapa, fill=255)
        # brillo diagonal que recorre los lingotes
        brillo = nueva_capa()
        bd = ImageDraw.Draw(brillo)
        x0 = -160 + (k / n) * 820
        bd.polygon([P(x0, 240), P(x0 + 36, 240), P(x0 + 136, 0), P(x0 + 100, 0)], fill=(255, 250, 235, 170))
        bd.polygon([P(x0 + 48, 240), P(x0 + 58, 240), P(x0 + 158, 0), P(x0 + 148, 0)], fill=(255, 250, 235, 110))
        brillo.putalpha(ImageChops.multiply(brillo.getchannel("A"), mascara))
        capa = Image.alpha_composite(capa, brillo)
        d = ImageDraw.Draw(capa)
        for x, y, inicio, tam in chispas:
            fase = ((k - inicio) % n) / n
            if fase < 0.3:
                vida = math.sin(math.pi * fase / 0.3)
                destello(d, P(x, y), tam * vida, con_alfa(LUZ, 255 * vida))
        cuadros.append(a_gif(capa))
    guardar("mercado", cuadros, 70)


# ---------------------------------------------------------------- producción
def produccion():
    n = 24
    ini, fin = (52, 196), (360, 92)
    largo = math.dist(ini, fin)
    ux, uy = (fin[0] - ini[0]) / largo, (fin[1] - ini[1]) / largo
    pila_x, pila_y = 418, 218
    rnd = random.Random(3)
    formas = [[(math.cos(a) * rnd.uniform(5, 8), math.sin(a) * rnd.uniform(4, 7)) for a in
               [i * math.pi / 3 for i in range(6)]] for _ in range(7)]
    cuadros = []
    for k in range(n):
        capa = nueva_capa()
        d = ImageDraw.Draw(capa)
        suelo(d, 222)
        # cancha de acopio
        d.polygon([P(366, 222), P(418, 168), P(470, 222)], fill=COBRE_OSCURO)
        # patas de la faja
        for f in (0.25, 0.55, 0.85):
            x, y = ini[0] + ux * largo * f, ini[1] + uy * largo * f
            linea(d, P(x, y + 8), P(x - 6, 222), 3, COBRE_OSCURO)
            linea(d, P(x, y + 8), P(x + 6, 222), 3, COBRE_OSCURO)
        # faja y rodillos
        linea(d, P(*ini), P(*fin), 12, COBRE)
        linea(d, P(ini[0] - uy * 4, ini[1] + ux * -4), P(fin[0] - uy * 4, fin[1] + ux * -4), 2, COBRE_CLARO)
        giro = 2 * math.pi * k / n
        for f in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            c = P(ini[0] + ux * largo * f, ini[1] + uy * largo * f)
            circulo(d, c, 7, fill=COBRE_OSCURO, outline=COBRE_CLARO, width=int(s(1.5)))
            for j in range(3):
                a = giro + j * 2 * math.pi / 3
                d.line([c, (c[0] + s(6) * math.cos(a), c[1] + s(6) * math.sin(a))], fill=COBRE_CLARO, width=int(s(1.2)))
        # mineral en movimiento
        for i, forma in enumerate(formas):
            u = (k / n + i / len(formas)) % 1.0
            if u < 0.82:
                dist = largo * (u / 0.82)
                x = ini[0] + ux * dist - uy * 11
                y = ini[1] + uy * dist + ux * -11
            else:
                f = (u - 0.82) / 0.18
                x = fin[0] + 40 * f
                y = fin[1] - 11 + (176 - fin[1]) * f * f
            d.polygon([P(x + px, y + py) for px, py in forma], fill=PLATA if i % 3 == 0 else (150, 120, 92, 255))
        cuadros.append(a_gif(capa))
    guardar("produccion", cuadros, 70)


# ------------------------------------------------------------------- equipos
def equipos():
    n = 16
    cuadros = []
    for k in range(n):
        capa = nueva_capa()
        d = ImageDraw.Draw(capa)
        t = k / n
        rebote = 1.2 * math.sin(4 * math.pi * t)
        # suelo con marcas que se desplazan (sensación de avance)
        suelo(d, 222)
        for i in range(8):
            x = (i * 64 - t * 64) % 512 - 16
            d.line([P(x, 230), P(x + 26, 230)], fill=con_alfa(LINEA_SUELO, 90), width=int(s(1.6)))
        # polvo detrás de la rueda trasera
        polvo = nueva_capa()
        pd = ImageDraw.Draw(polvo)
        for i in range(4):
            f = ((t * 2) + i / 4) % 1.0
            circulo(pd, P(140 - 90 * f, 206 - 22 * f), 8 + 16 * f, fill=(214, 176, 138, int(150 * (1 - f))))
        capa = Image.alpha_composite(capa, resplandor(polvo, 2))
        d = ImageDraw.Draw(capa)
        y0 = rebote
        # chasis
        d.rounded_rectangle([P(150, 160 + y0), P(392, 178 + y0)], radius=s(4), fill=COBRE_OSCURO)
        # tolva con carga
        d.polygon([P(140, 116 + y0), P(316, 106 + y0), P(330, 164 + y0), P(160, 164 + y0)], fill=COBRE)
        d.polygon([P(148, 116 + y0), P(176, 98 + y0), P(206, 108 + y0), P(240, 92 + y0), P(276, 104 + y0), P(306, 100 + y0), P(312, 108 + y0)], fill=(150, 120, 92, 255))
        d.line([P(140, 116 + y0), P(316, 106 + y0)], fill=COBRE_CLARO, width=int(s(3)))
        # cabina
        d.rounded_rectangle([P(334, 122 + y0), P(388, 166 + y0)], radius=s(5), fill=COBRE)
        d.rounded_rectangle([P(344, 130 + y0), P(380, 148 + y0)], radius=s(3), fill=(60, 74, 84, 255))
        d.rectangle([P(318, 112 + y0), P(394, 120 + y0)], fill=COBRE_CLARO)
        # faro
        luz = nueva_capa()
        circulo(ImageDraw.Draw(luz), P(392, 156 + y0), 9, fill=(255, 230, 170, 150))
        capa = Image.alpha_composite(capa, resplandor(luz, 4))
        d = ImageDraw.Draw(capa)
        circulo(d, P(391, 156 + y0), 3, fill=LUZ)
        # ruedas gigantes con rayos que giran
        giro = 2 * math.pi * t * 2
        for cx in (196, 352):
            c = P(cx, 190)
            circulo(d, c, 31, fill=(70, 56, 46, 255))
            circulo(d, c, 31, outline=COBRE_OSCURO, width=int(s(3)))
            circulo(d, c, 14, fill=COBRE)
            for j in range(5):
                a = giro + j * 2 * math.pi / 5
                d.line([(c[0] + s(15) * math.cos(a), c[1] + s(15) * math.sin(a)),
                        (c[0] + s(27) * math.cos(a), c[1] + s(27) * math.sin(a))], fill=COBRE_OSCURO, width=int(s(4)))
            circulo(d, c, 4, fill=COBRE_CLARO)
        cuadros.append(a_gif(capa))
    guardar("equipos", cuadros, 60)


# -------------------------------------------------------------------- costos
def pila(d, cx, base, cantidad):
    for i in range(cantidad):
        y = base - i * 9
        d.ellipse([P(cx - 36, y - 9), P(cx + 36, y + 9)], fill=COBRE_OSCURO)
        d.rectangle([P(cx - 36, y - 9), P(cx + 36, y)], fill=COBRE_OSCURO)
        d.arc([P(cx - 36, y - 9), P(cx + 36, y + 9)], 0, 180, fill=(214, 168, 52, 255), width=int(s(1.6)))
        d.ellipse([P(cx - 36, y - 18), P(cx + 36, y)], fill=ORO)
        d.ellipse([P(cx - 26, y - 14), P(cx + 26, y - 4)], outline=(170, 128, 30, 255), width=int(s(1.5)))


def costos():
    n = 24
    letra = fuente(30)
    cuadros = []
    for k in range(n):
        capa = nueva_capa()
        d = ImageDraw.Draw(capa)
        suelo(d, 222)
        pila(d, 140, 214, 5)
        pila(d, 340, 214, 3)
        pila(d, 240, 214, 2)
        t = k / n
        cy = 92 + 8 * math.sin(2 * math.pi * t)
        ancho = abs(math.cos(math.pi * t)) * 38 + 3
        # sombra de la moneda
        sombra = nueva_capa()
        ImageDraw.Draw(sombra).ellipse([P(240 - ancho, 188), P(240 + ancho, 198)], fill=(0, 0, 0, 110))
        capa = Image.alpha_composite(capa, resplandor(sombra, 2))
        d = ImageDraw.Draw(capa)
        canto = COBRE_OSCURO if ancho < 30 else (170, 128, 30, 255)
        d.ellipse([P(240 - ancho - 3, cy - 40), P(240 + ancho + 3, cy + 40)], fill=canto)
        d.ellipse([P(240 - ancho, cy - 38), P(240 + ancho, cy + 38)], fill=ORO)
        if ancho > 14:
            d.ellipse([P(240 - ancho * 0.78, cy - 30), P(240 + ancho * 0.78, cy + 30)], outline=(170, 128, 30, 255), width=int(s(2)))
        if ancho > 24:
            texto = Image.new("RGBA", (s(60), s(60)), (0, 0, 0, 0))
            ImageDraw.Draw(texto).text((s(30), s(30)), "$", font=letra, fill=(120, 84, 20, 255), anchor="mm")
            texto = texto.resize((max(1, int(s(60) * ancho / 41)), s(60)), Image.LANCZOS)
            capa.alpha_composite(texto, (int(s(240) - texto.width / 2), int(s(cy) - s(30))))
            d = ImageDraw.Draw(capa)
        if 0.4 < t < 0.6:
            destello(d, P(240 + ancho * 0.6, cy - 26), 7 * math.sin(math.pi * (t - 0.4) / 0.2), LUZ)
        cuadros.append(a_gif(capa))
    guardar("costos", cuadros, 70)


# ----------------------------------------------------------------- seguridad
def seguridad():
    n = 32
    check = [(212, 128), (220, 138), (238, 112)]
    cuadros = []
    for k in range(n):
        capa = nueva_capa()
        t = k / n
        # baliza: destello giratorio
        brillo = (math.sin(2 * math.pi * t * 4) + 1) / 2
        halo = nueva_capa()
        circulo(ImageDraw.Draw(halo), P(372, 70), 14 + 10 * brillo, fill=(242, 193, 78, int(90 + 140 * brillo)))
        capa = Image.alpha_composite(capa, resplandor(halo, 8))
        d = ImageDraw.Draw(capa)
        suelo(d, 222)
        linea(d, P(372, 86), P(372, 222), 5, COBRE_OSCURO)
        d.rectangle([P(358, 216), P(386, 222)], fill=COBRE_OSCURO)
        d.pieslice([P(360, 58), P(384, 82)], 180, 360, fill=con_alfa(AMBAR, 160 + 95 * brillo))
        d.rectangle([P(360, 70), P(384, 86)], fill=con_alfa(AMBAR, 160 + 95 * brillo))
        # cono de seguridad
        d.polygon([P(92, 222), P(108, 172), P(118, 172), P(134, 222)], fill=COBRE)
        d.polygon([P(100, 198), P(126, 198), P(122, 186), P(104, 186)], fill=(235, 230, 220, 255))
        d.rectangle([P(86, 218), P(140, 224)], fill=COBRE_OSCURO)

        # supervisor (de perfil, mirando a la derecha)
        cad, hom = P(186, 168), P(190, 102)
        linea(d, cad, P(176, 222), 10, COBRE)
        linea(d, cad, P(198, 222), 10, COBRE)
        linea(d, cad, hom, 22, COBRE)
        # chaleco con cintas reflectivas
        d.rectangle([P(178, 124), P(202, 129)], fill=(235, 230, 220, 255))
        d.rectangle([P(178, 146), P(202, 151)], fill=(235, 230, 220, 255))
        cab = P(194, 82)
        circulo(d, cab, 11, fill=COBRE)
        d.pieslice([cab[0] - s(14), cab[1] - s(17), cab[0] + s(14), cab[1] + s(11)], 180, 360, fill=COBRE_CLARO)
        linea(d, (cab[0] - s(14), cab[1] - s(3)), (cab[0] + s(18), cab[1] - s(3)), 3, COBRE_CLARO)
        circulo(d, (cab[0] + s(12), cab[1] - s(8)), 3, fill=LUZ)
        # portapapeles
        d.rounded_rectangle([P(206, 100), P(246, 148)], radius=s(3), fill=(70, 56, 46, 255), outline=COBRE_CLARO, width=int(s(2)))
        d.rectangle([P(218, 96), P(234, 103)], fill=COBRE_CLARO)
        for i, y in enumerate((110, 120)):
            d.line([P(212, y), P(240, y)], fill=con_alfa(COBRE_CLARO, 140), width=int(s(1.5)))
        # brazo que sostiene
        linea(d, hom, P(204, 128), 7, COBRE)
        # check que se dibuja de a poco
        prog = min(1.0, max(0.0, (t - 0.15) / 0.4))
        tramos = [(check[0], check[1]), (check[1], check[2])]
        largos = [math.dist(a, b) for a, b in tramos]
        total, avance = sum(largos), prog * sum(largos)
        punta = check[0]
        for (a, b), l in zip(tramos, largos):
            if avance <= 0:
                break
            f = min(1.0, avance / l)
            punta = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            linea(d, P(*a), P(*punta), 4, (111, 207, 151, 255))
            avance -= l
        # brazo que escribe, siguiendo la punta del check
        mano = punta if 0.15 < t < 0.75 else (230, 140)
        linea(d, hom, P(200, 116), 7, COBRE)
        linea(d, P(200, 116), P(mano[0] - 2, mano[1] + 4), 6, COBRE)
        linea(d, P(mano[0] - 2, mano[1] + 4), P(mano[0] + 3, mano[1] - 3), 2, COBRE_CLARO)
        cuadros.append(a_gif(capa))
    guardar("seguridad", cuadros, 70)


# ---------------------------------------------------------------------- perú
CONTORNO_PERU = [
    (-81.3, -4.3), (-80.3, -3.4), (-79.0, -4.4), (-78.4, -3.5), (-77.0, -2.6), (-75.6, -1.5),
    (-75.2, -0.1), (-73.6, -1.3), (-72.9, -2.4), (-70.1, -2.6), (-70.0, -4.2), (-72.9, -5.2),
    (-73.2, -6.5), (-73.9, -7.4), (-72.8, -9.0), (-70.5, -9.5), (-70.6, -11.0), (-69.0, -10.9),
    (-68.7, -12.6), (-69.4, -15.3), (-69.0, -16.4), (-69.6, -17.3), (-70.4, -18.35),
    (-71.4, -17.7), (-74.3, -15.9), (-76.2, -13.9), (-77.0, -12.2), (-78.5, -9.9),
    (-79.9, -7.2), (-81.1, -6.0),
]
MINA = (-71.5, -16.4)  # Arequipa


def peru():
    n = 32
    gc, gr = (140, 120), 84
    escala, x0, y0 = 9.6, 316, 30

    def mapa(lon, lat):
        return P(x0 + (lon + 81.4) * escala, y0 + (-lat) * escala)

    cuadros = []
    for k in range(n):
        t = k / n
        capa = nueva_capa()
        # globo
        halo = nueva_capa()
        circulo(ImageDraw.Draw(halo), P(*gc), gr + 6, fill=(184, 115, 51, 70))
        capa = Image.alpha_composite(capa, resplandor(halo, 10))
        d = ImageDraw.Draw(capa)
        circulo(d, P(*gc), gr, fill=(30, 24, 20, 255), outline=COBRE, width=int(s(2.5)))
        for lat in (-60, -30, 0, 30, 60):
            y = gc[1] + gr * math.sin(math.radians(lat))
            mx = gr * math.cos(math.radians(lat))
            d.line([P(gc[0] - mx, y), P(gc[0] + mx, y)], fill=con_alfa(COBRE, 120), width=int(s(1.2)))
        fase = math.radians(30) * t
        for j in range(12):
            phi = fase + math.radians(30 * j)
            if math.cos(phi) <= 0:
                continue
            pts = [P(gc[0] + gr * math.cos(math.radians(la)) * math.sin(phi), gc[1] + gr * math.sin(math.radians(la)))
                   for la in range(-90, 91, 6)]
            d.line(pts, fill=con_alfa(COBRE_CLARO, 90 + 120 * math.cos(phi)), width=int(s(1.3)))
        # línea punteada del globo al mapa
        for i in range(10):
            fx = 232 + i * 9
            d.line([P(fx, 120 + i * 1.2), P(fx + 4, 120 + i * 1.2 + 0.5)], fill=con_alfa(COBRE_CLARO, 150), width=int(s(1.4)))
        # mapa del Perú
        d.polygon([mapa(*p) for p in CONTORNO_PERU], fill=(150, 96, 52, 255), outline=COBRE_CLARO)
        # pulso en la mina
        c = mapa(*MINA)
        for desfase in (0.0, 0.5):
            f = (t + desfase) % 1.0
            r = 3 + 16 * f
            d.ellipse([c[0] - s(r), c[1] - s(r), c[0] + s(r), c[1] + s(r)], outline=con_alfa(LUZ, 230 * (1 - f)), width=int(s(1.8)))
        circulo(d, c, 4, fill=LUZ)
        cuadros.append(a_gif(capa))
    guardar("peru", cuadros, 70)


if __name__ == "__main__":
    mercado()
    produccion()
    equipos()
    costos()
    seguridad()
    peru()
