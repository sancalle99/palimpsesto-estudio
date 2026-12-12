"""Personaje del canal ("el Cronista") dibujado por código: sin IA, sin licencias, animable.

Diseño propio de Palimpsesto: cabeza redonda color pergamino con trazo de tinta, ojos de punto,
cejas expresivas, cuerpo de línea y bufanda cinabrio (la firma del canal). Se dibuja a 2× y se reduce
para suavizar los bordes. Uso: `dibujar(img, x, y, alto, pose)` con `pose` = dict(brazo=ángulo en
grados del brazo derecho, ojos='abiertos'|'cerrados', boca='neutra'|'abierta'|'sonrisa',
cejas='neutras'|'arriba'|'ceño', mira=-1..1 (dirección de la mirada), sombrero=None|'monje'|'chistera').
"""
import math

from PIL import Image, ImageDraw

TINTA, PERG, CINA = (43, 42, 51), (236, 225, 200), (158, 43, 37)


def dibujar(img, x, y, alto, pose=None):
    """(x, y) = punto entre los pies; alto = altura total en px."""
    p = {"brazo": -20, "ojos": "abiertos", "boca": "neutra", "cejas": "neutras", "mira": 0.3, "sombrero": None}
    p.update(pose or {})
    k = 2  # superresolución
    W, H = int(alto * 1.2) * k, int(alto * 1.15) * k
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    u = alto * k / 100  # unidad: 1 % de la altura
    cx, pie = W / 2, H - 2 * u
    g = max(2, int(2.4 * u))  # grosor de trazo
    r = 17 * u  # radio de la cabeza
    cuello = pie - 58 * u
    cy = cuello - r * 0.92
    # piernas y cuerpo
    cadera = pie - 26 * u
    d.line((cx, cuello, cx, cadera), fill=TINTA, width=g)
    d.line((cx, cadera, cx - 9 * u, pie), fill=TINTA, width=g)
    d.line((cx, cadera, cx + 9 * u, pie), fill=TINTA, width=g)
    # brazos (izquierdo fijo, derecho con ángulo)
    hombro = cuello + 7 * u
    d.line((cx, hombro, cx - 12 * u, hombro + 18 * u), fill=TINTA, width=g)
    a = math.radians(p["brazo"])
    codo = (cx + 11 * u * math.cos(a * 0.5), hombro - 11 * u * math.sin(a * 0.5) + 4 * u)
    mano = (codo[0] + 12 * u * math.cos(a), codo[1] - 12 * u * math.sin(a))
    d.line((cx, hombro, *codo), fill=TINTA, width=g)
    d.line((*codo, *mano), fill=TINTA, width=g)
    d.ellipse((mano[0] - 2.2 * u, mano[1] - 2.2 * u, mano[0] + 2.2 * u, mano[1] + 2.2 * u), fill=TINTA)
    # bufanda cinabrio (firma del canal)
    d.rounded_rectangle((cx - 9 * u, cuello - 2 * u, cx + 9 * u, cuello + 4 * u), radius=int(3 * u), fill=CINA)
    d.polygon([(cx + 3 * u, cuello + 2 * u), (cx + 9 * u, cuello + 2 * u), (cx + 7 * u, cuello + 17 * u), (cx + 2 * u, cuello + 15 * u)], fill=CINA)
    # cabeza
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PERG, outline=TINTA, width=g)
    ox = p["mira"] * 4 * u
    for s in (-1, 1):
        ex, ey = cx + s * 6 * u + ox, cy - 1 * u
        if p["ojos"] == "cerrados":
            d.line((ex - 2.2 * u, ey, ex + 2.2 * u, ey), fill=TINTA, width=max(2, int(1.6 * u)))
        else:
            d.ellipse((ex - 2.2 * u, ey - 2.6 * u, ex + 2.2 * u, ey + 2.6 * u), fill=TINTA)
        dy = {"neutras": 0, "arriba": -2.2 * u, "ceño": 1.2 * u}[p["cejas"]]
        inc = {"neutras": 0, "arriba": 0, "ceño": 1.8 * u}[p["cejas"]] * s
        d.line((ex - 3 * u, ey - 6 * u + dy - inc, ex + 3 * u, ey - 6 * u + dy + inc), fill=TINTA, width=max(2, int(1.6 * u)))
    bx, by = cx + ox, cy + 8 * u
    if p["boca"] == "abierta":
        d.ellipse((bx - 3 * u, by - 2 * u, bx + 3 * u, by + 3 * u), fill=TINTA)
    elif p["boca"] == "sonrisa":
        d.arc((bx - 5 * u, by - 5 * u, bx + 5 * u, by + 2 * u), 20, 160, fill=TINTA, width=max(2, int(1.6 * u)))
    else:
        d.line((bx - 3.5 * u, by, bx + 3.5 * u, by), fill=TINTA, width=max(2, int(1.6 * u)))
    if p["sombrero"] == "monje":  # capucha
        d.chord((cx - r * 1.12, cy - r * 1.15, cx + r * 1.12, cy + r * 0.9), 180, 360, fill=(92, 74, 58), outline=TINTA, width=g)
    elif p["sombrero"] == "chistera":
        d.rectangle((cx - r * 0.6, cy - r * 1.9, cx + r * 0.6, cy - r * 0.85), fill=TINTA)
        d.rectangle((cx - r * 0.95, cy - r * 0.95, cx + r * 0.95, cy - r * 0.8), fill=TINTA)
    capa = capa.resize((W // k, H // k), Image.LANCZOS)
    img.paste(capa, (int(x - capa.width / 2), int(y - capa.height)), capa)
