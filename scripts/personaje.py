"""Personajes del canal dibujados por código: sin IA, sin licencias, animables.

El Cronista (diseño propio de Palimpsesto): cabeza redonda color pergamino con trazo de tinta, ojos de punto,
cejas expresivas, cuerpo de línea y bufanda cinabrio (la firma del canal). Los personajes históricos usan la
misma lógica de trazo con atuendo propio (`REPARTO`) y son caricaturas evidentes: nunca un retrato.
Se dibuja a 2× y se reduce para suavizar los bordes.

`figura(alto, pose)` devuelve el sprite (RGBA, con los pies en el centro inferior); `dibujar(img, x, y, alto, pose)`
lo pega. Claves de `pose`:
  brazo / brazo_izq  ángulo en grados (0 = horizontal, 90 = arriba, negativo = abajo)
  ojos  abiertos|cerrados · boca  neutra|abierta|sonrisa|triste · cejas  neutras|arriba|ceño · mira  -1..1
  sombrero  None|monje|chistera|detective|gorra|curia|corona|tiara|birrete|mitra|bicornio|samurai|halo|laurel
  bufanda, tunica, barba, pelo  color (hex) o None · manchas  bool · mano  None|lupa|pluma|moneda|medalla|riendas|cetro
"""
import math
from functools import lru_cache

from PIL import Image, ImageDraw

TINTA, PERG, CINA = (43, 42, 51), (236, 225, 200), (158, 43, 37)
ORO, GRIS, BLANCO = (196, 154, 74), (140, 133, 118), (250, 246, 236)
BASE = {"brazo": -20, "brazo_izq": -56, "ojos": "abiertos", "boca": "neutra", "cejas": "neutras", "mira": 0.3,
        "sombrero": None, "bufanda": "#9E2B25", "tunica": None, "barba": None, "pelo": None, "manchas": False, "mano": None}

# Atuendos de las caricaturas. Orientativos: el expediente no documenta el aspecto de nadie.
REPARTO = {
    "cronista": {},
    "valla": {"bufanda": None, "tunica": "#4A5568", "sombrero": "birrete"},
    "constantino": {"bufanda": None, "tunica": "#7A3B5E", "sombrero": "corona"},
    "silvestre": {"bufanda": None, "tunica": "#E8DCC0", "sombrero": "tiara", "barba": "#B8B0A0"},
    "medico": {"bufanda": None, "tunica": "#8A9A7B", "barba": "#6B6257"},
    "apostol": {"bufanda": None, "tunica": "#C9B994", "sombrero": "halo", "barba": "#A79F90"},
    "obispo": {"bufanda": None, "tunica": "#A6926E", "sombrero": "mitra", "barba": "#8C8576"},
    "papa": {"bufanda": None, "tunica": "#E8DCC0", "sombrero": "tiara"},
    "rey": {"bufanda": None, "tunica": "#5B6E4F", "sombrero": "corona", "barba": "#6B4A32"},
    "alfonso": {"bufanda": None, "tunica": "#8C6A2F", "sombrero": "corona", "pelo": "#5A4030"},
    "emperador": {"bufanda": None, "tunica": "#3F5570", "sombrero": "corona"},
    "monje": {"bufanda": None, "tunica": "#5C4A3A", "sombrero": "monje"},
    "cusa": {"bufanda": None, "tunica": "#7B2D2A", "sombrero": "curia"},
    "dante": {"bufanda": None, "tunica": "#8E3B34", "sombrero": "laurel"},
    "clerigo": {"bufanda": None, "tunica": "#2F2E38", "sombrero": "curia"},
    "caballero": {"bufanda": None, "tunica": "#6E6553", "pelo": "#5A4030", "barba": "#5A4030"},
    "napoleon": {"bufanda": None, "tunica": "#2F3A56", "sombrero": "bicornio"},
    "samurai": {"bufanda": None, "tunica": "#7A2F2A", "sombrero": "samurai"},
}


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c


def figura(alto, pose=None):
    p = dict(BASE)
    pose = dict(pose or {})
    p.update(REPARTO.get(pose.pop("quien", "cronista"), {}))
    p.update(pose)
    p["brazo"], p["brazo_izq"] = round(p["brazo"] / 3) * 3, round(p["brazo_izq"] / 3) * 3
    p["mira"] = round(p["mira"], 1)
    return _figura(int(alto), tuple(sorted(p.items(), key=lambda kv: kv[0])))


@lru_cache(maxsize=400)
def _figura(alto, items):
    p = dict(items)
    k = 2  # superresolución
    W, H = int(alto * 1.3) * k, int(alto * 1.42) * k
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    u = alto * k / 100  # unidad: 1 % de la altura
    cx, pie = W / 2, H - 2 * u
    g, f = max(2, int(2.4 * u)), max(2, int(1.6 * u))  # trazos grueso y fino
    r = 17 * u  # radio de la cabeza
    cuello = pie - 58 * u
    cy = cuello - r * 0.92
    cadera, hombro = pie - 26 * u, cuello + 7 * u
    # piernas y cuerpo
    d.line((cx, cuello, cx, cadera), fill=TINTA, width=g)
    d.line((cx, cadera, cx - 9 * u, pie), fill=TINTA, width=g)
    d.line((cx, cadera, cx + 9 * u, pie), fill=TINTA, width=g)

    def brazo(ang, lado):
        a = math.radians(ang)
        codo = (cx + lado * 11 * u * math.cos(a * 0.5), hombro - 11 * u * math.sin(a * 0.5) + 4 * u)
        mano = (codo[0] + lado * 12 * u * math.cos(a), codo[1] - 12 * u * math.sin(a))
        d.line((cx, hombro, *codo), fill=TINTA, width=g)
        d.line((*codo, *mano), fill=TINTA, width=g)
        d.ellipse((mano[0] - 2.2 * u, mano[1] - 2.2 * u, mano[0] + 2.2 * u, mano[1] + 2.2 * u), fill=TINTA)
        return mano
    if p["tunica"]:
        d.polygon([(cx - 6 * u, cuello), (cx + 6 * u, cuello), (cx + 15 * u, pie - 5 * u), (cx - 15 * u, pie - 5 * u)],
                  fill=_hex(p["tunica"]), outline=TINTA, width=g)
    brazo(p["brazo_izq"], -1)
    mx, my = brazo(p["brazo"], 1)
    # objeto en la mano
    m = p["mano"]
    if m == "lupa":
        d.line((mx, my, mx + 5 * u, my - 7 * u), fill=TINTA, width=g)
        d.ellipse((mx + 2 * u, my - 23 * u, mx + 18 * u, my - 7 * u), fill=(255, 255, 255, 110), outline=TINTA, width=g)
    elif m == "pluma":
        d.polygon([(mx, my), (mx + 5 * u, my - 20 * u), (mx + 11 * u, my - 23 * u), (mx + 8 * u, my - 12 * u)], fill=BLANCO, outline=TINTA, width=f)
        d.line((mx - 2 * u, my + 5 * u, mx + 9 * u, my - 20 * u), fill=TINTA, width=f)
    elif m in ("moneda", "medalla"):
        if m == "medalla":
            d.polygon([(mx - 4 * u, my - 14 * u), (mx + 4 * u, my - 14 * u), (mx + 2 * u, my), (mx - 2 * u, my)], fill=CINA)
        d.ellipse((mx - 6 * u, my - 6 * u, mx + 6 * u, my + 6 * u), fill=ORO, outline=TINTA, width=f)
    elif m == "cetro":
        d.line((mx, my + 14 * u, mx, my - 18 * u), fill=ORO, width=g)
        d.ellipse((mx - 3 * u, my - 23 * u, mx + 3 * u, my - 17 * u), fill=ORO, outline=TINTA, width=f)
    elif m == "riendas":
        d.arc((mx, my - 14 * u, mx + 26 * u, my + 8 * u), 20, 180, fill=(92, 74, 58), width=f)
    if p["bufanda"]:  # firma del canal
        b = _hex(p["bufanda"])
        d.rounded_rectangle((cx - 9 * u, cuello - 2 * u, cx + 9 * u, cuello + 4 * u), radius=int(3 * u), fill=b)
        d.polygon([(cx + 3 * u, cuello + 2 * u), (cx + 9 * u, cuello + 2 * u), (cx + 7 * u, cuello + 17 * u), (cx + 2 * u, cuello + 15 * u)], fill=b)
    # cabeza
    s = p["sombrero"]
    if s == "halo":
        d.ellipse((cx - r * 1.45, cy - r * 1.45, cx + r * 1.45, cy + r * 1.45), fill=ORO, outline=TINTA, width=f)
    if p["pelo"]:
        d.ellipse((cx - r * 1.14, cy - r * 1.12, cx + r * 1.14, cy + r * 0.95), fill=_hex(p["pelo"]), outline=TINTA, width=f)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=PERG, outline=TINTA, width=g)
    ox = p["mira"] * 4 * u
    if p["barba"]:
        d.chord((cx - r * 0.93, cy - r * 0.75, cx + r * 0.93, cy + r * 1.35), 10, 170, fill=_hex(p["barba"]), outline=TINTA, width=f)
    if p["manchas"]:
        for dx, dy, q in ((-11, 3, 2.2), (-8, 9, 1.6), (11, 5, 2.4), (8, -11, 1.8), (-3, 13, 1.7), (12, -3, 1.5)):
            d.ellipse((cx + (dx - q) * u, cy + (dy - q) * u, cx + (dx + q) * u, cy + (dy + q) * u), fill=(190, 96, 84))
    for l in (-1, 1):
        ex, ey = cx + l * 6 * u + ox, cy - 1 * u
        if p["ojos"] == "cerrados":
            d.line((ex - 2.2 * u, ey, ex + 2.2 * u, ey), fill=TINTA, width=f)
        else:
            d.ellipse((ex - 2.2 * u, ey - 2.6 * u, ex + 2.2 * u, ey + 2.6 * u), fill=TINTA)
        dy = {"neutras": 0, "arriba": -2.2 * u, "ceño": 1.2 * u}[p["cejas"]]
        inc = {"neutras": 0, "arriba": 0, "ceño": -1.8 * u}[p["cejas"]] * l
        d.line((ex - 3 * u, ey - 6 * u + dy - inc, ex + 3 * u, ey - 6 * u + dy + inc), fill=TINTA, width=f)
    bx, by = cx + ox, cy + 8 * u
    if p["boca"] == "abierta":
        d.ellipse((bx - 3 * u, by - 2 * u, bx + 3 * u, by + 3 * u), fill=TINTA)
    elif p["boca"] == "sonrisa":
        d.arc((bx - 5 * u, by - 5 * u, bx + 5 * u, by + 2 * u), 20, 160, fill=TINTA, width=f)
    elif p["boca"] == "triste":
        d.arc((bx - 4 * u, by, bx + 4 * u, by + 6 * u), 200, 340, fill=TINTA, width=f)
    else:
        d.line((bx - 3.5 * u, by, bx + 3.5 * u, by), fill=TINTA, width=f)
    _sombrero(d, s, cx, cy, r, g, f)
    return capa.resize((W // k, H // k), Image.LANCZOS)


def _sombrero(d, s, cx, cy, r, g, f):
    X = lambda v: cx + v * r
    Y = lambda v: cy + v * r
    P = lambda *q: [(X(a), Y(b)) for a, b in q]
    if s == "monje":  # capucha
        d.chord((X(-1.12), Y(-1.15), X(1.12), Y(0.9)), 180, 360, fill=(92, 74, 58), outline=TINTA, width=g)
    elif s == "chistera":
        d.rectangle((X(-0.6), Y(-1.9), X(0.6), Y(-0.85)), fill=TINTA)
        d.rectangle((X(-0.95), Y(-0.95), X(0.95), Y(-0.8)), fill=TINTA)
    elif s == "detective":
        d.chord((X(-0.95), Y(-1.5), X(0.95), Y(0.1)), 180, 360, fill=(140, 112, 78), outline=TINTA, width=g)
        d.polygon(P((-1.4, -0.55), (-0.7, -0.8), (-0.7, -0.6)), fill=(110, 88, 62), outline=TINTA, width=f)
        d.polygon(P((1.4, -0.55), (0.7, -0.8), (0.7, -0.6)), fill=(110, 88, 62), outline=TINTA, width=f)
        d.line((X(0), Y(-1.5), X(0), Y(-0.72)), fill=TINTA, width=f)
        d.ellipse((X(-0.12), Y(-1.62), X(0.12), Y(-1.4)), fill=TINTA)
    elif s == "gorra":
        d.chord((X(-0.95), Y(-1.35), X(0.95), Y(0.0)), 180, 360, fill=(110, 101, 83), outline=TINTA, width=g)
        d.rounded_rectangle((X(0.3), Y(-0.78), X(1.45), Y(-0.6)), int(r * 0.08), fill=TINTA)
    elif s == "curia":  # birreta
        d.polygon(P((-0.85, -0.7), (-0.75, -1.35), (0, -1.2), (0.75, -1.35), (0.85, -0.7)), fill=CINA, outline=TINTA, width=g)
        d.ellipse((X(-0.13), Y(-1.42), X(0.13), Y(-1.16)), fill=CINA, outline=TINTA, width=f)
    elif s == "birrete":  # bonete blando de humanista
        d.rounded_rectangle((X(-0.98), Y(-1.42), X(0.98), Y(-0.72)), int(r * 0.32), fill=(122, 45, 42), outline=TINTA, width=g)
        d.rounded_rectangle((X(-1.05), Y(-0.92), X(1.05), Y(-0.64)), int(r * 0.12), fill=(94, 32, 30), outline=TINTA, width=f)
    elif s == "corona":
        d.polygon(P((-0.8, -0.65), (-0.9, -1.4), (-0.45, -1.05), (0, -1.55), (0.45, -1.05), (0.9, -1.4), (0.8, -0.65)), fill=ORO, outline=TINTA, width=g)
        for a in (-0.45, 0, 0.45):
            d.ellipse((X(a - 0.09), Y(-0.92), X(a + 0.09), Y(-0.74)), fill=CINA)
    elif s == "tiara":  # phrygium: gorro alto y blanco con banda dorada
        d.polygon(P((-0.78, -0.62), (-0.62, -1.5), (0, -2.05), (0.62, -1.5), (0.78, -0.62)), fill=BLANCO, outline=TINTA, width=g)
        d.rectangle((X(-0.8), Y(-0.85), X(0.8), Y(-0.6)), fill=ORO, outline=TINTA, width=f)
    elif s == "mitra":
        d.polygon(P((-0.75, -0.65), (-0.7, -1.4), (0, -2.0), (0.7, -1.4), (0.75, -0.65)), fill=(217, 203, 176), outline=TINTA, width=g)
        d.line((X(0), Y(-1.8), X(0), Y(-0.7)), fill=CINA, width=g)
        d.line((X(-0.45), Y(-1.2), X(0.45), Y(-1.2)), fill=CINA, width=g)
    elif s == "bicornio":
        d.chord((X(-1.45), Y(-1.75), X(1.45), Y(0.35)), 180, 360, fill=TINTA)
        d.ellipse((X(0.3), Y(-1.3), X(0.62), Y(-0.98)), fill=CINA, outline=BLANCO, width=f)
    elif s == "samurai":
        d.chord((X(-1.1), Y(-1.4), X(1.1), Y(0.3)), 180, 360, fill=(70, 66, 76), outline=TINTA, width=g)
        d.arc((X(-0.7), Y(-2.2), X(0.7), Y(-0.75)), 20, 160, fill=ORO, width=int(g * 1.4))
    elif s == "laurel":
        for a in range(200, 345, 18):
            t = math.radians(a)
            x, y = X(1.02 * math.cos(t)), Y(1.02 * math.sin(t))
            d.ellipse((x - r * 0.17, y - r * 0.1, x + r * 0.17, y + r * 0.1), fill=(91, 110, 79), outline=TINTA, width=f)


def dibujar(img, x, y, alto, pose=None):
    """(x, y) = punto entre los pies; alto = altura total en px."""
    capa = figura(alto, pose)
    img.paste(capa, (int(x - capa.width / 2), int(y - capa.height)), capa)
