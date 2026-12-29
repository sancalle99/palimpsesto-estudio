"""Personajes del canal dibujados por código: sin IA, sin licencias, animables.

El Cronista (diseño propio de Palimpsesto): cabeza redonda color pergamino con trazo de tinta, ojos de punto,
cejas expresivas, abrigo gris tinta y bufanda cinabrio (la firma del canal). Los personajes históricos usan la
misma lógica de trazo con atuendo propio (`REPARTO`) y son caricaturas evidentes: nunca un retrato.
Se dibuja a 3× y se reduce para suavizar los bordes.

Cada dibujo es UNA silueta (petición del Director, 27-dic-2026): las partes son curvas que se funden con `unir`,
con un solo contorno grueso por fuera y, dentro, solo líneas finas donde hace falta separar.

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
ABRIGO = (92, 88, 102)  # el Cronista
BASE = {"brazo": -20, "brazo_izq": -56, "ojos": "abiertos", "boca": "neutra", "cejas": "neutras", "mira": 0.3,
        "sombrero": None, "bufanda": "#9E2B25", "tunica": None, "barba": None, "pelo": None, "manchas": False, "mano": None,
        "corto": False, "gafas": False, "bigote": None, "sudor": False}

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
    "piri": {"bufanda": None, "tunica": "#2F6068", "sombrero": "turbante", "barba": "#4A3A30"},
    "kemal": {"bufanda": None, "tunica": "#8A3A2E", "sombrero": "turbante", "barba": "#8E8678"},
    "sultan": {"bufanda": None, "tunica": "#6A4A7A", "sombrero": "turbante_pluma", "bigote": "#3A2E28"},
    "colon": {"bufanda": None, "tunica": "#5A4636", "sombrero": "boina", "pelo": "#B9AE9C"},
    "cautivo": {"bufanda": None, "tunica": "#B5A683", "pelo": "#5A4030", "barba": "#5A4030"},
    "marinero": {"bufanda": None, "tunica": "#6F7F5C", "sombrero": "gorro", "bigote": "#4A3A30"},
    "genoves": {"bufanda": None, "tunica": "#7A2F3A", "sombrero": "birrete", "barba": "#8C8576"},
    "notario": {"bufanda": None, "tunica": "#2F2E38", "sombrero": "boina", "gafas": True},
    "brandan": {"bufanda": None, "tunica": "#6B5A46", "sombrero": "monje", "barba": "#A79F90"},
    "kahle": {"tunica": None, "bufanda": None, "sombrero": "fieltro", "gafas": True, "bigote": "#6B6257"},
    "hapgood": {"tunica": None, "bufanda": None, "pelo": "#8C8576", "corto": True, "gafas": True},
    "mallery": {"tunica": None, "bufanda": None, "sombrero": "capitan"},
    "oficial": {"tunica": None, "bufanda": None, "sombrero": "capitan", "bigote": "#4A3A30"},
    "geologo": {"tunica": None, "bufanda": None, "sombrero": "fieltro", "barba": "#7A5A40"},
    "guedes": {"tunica": None, "bufanda": None, "pelo": "#B9B0A2", "corto": True},
    "almagia": {"tunica": None, "bufanda": None, "pelo": "#4A4038", "corto": True, "gafas": True, "bigote": "#4A4038"},
}


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c


def curva(pts, n=7):
    """Curva cerrada y suave (Catmull-Rom) que pasa por los puntos."""
    m, sal = len(pts), []
    for i in range(m):
        a, b, c, e = pts[i - 1], pts[i], pts[(i + 1) % m], pts[(i + 2) % m]
        for j in range(n):
            t = j / n
            sal.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - e[k]) * t * t
                                    + (3 * b[k] - a[k] - 3 * c[k] + e[k]) * t ** 3) for k in (0, 1)))
    return sal


def miembro(p0, p1, p2, a0, a1, a2, n=12):
    """Extremidad curva de p0 a p2 que pasa por p1, con medio grosor a0, a1 y a2."""
    q = [2 * p1[k] - (p0[k] + p2[k]) / 2 for k in (0, 1)]
    izq, der = [], []
    for i in range(n + 1):
        t = i / n
        x, y = ((1 - t) ** 2 * p0[k] + 2 * t * (1 - t) * q[k] + t * t * p2[k] for k in (0, 1))
        dx, dy = (2 * (1 - t) * (q[k] - p0[k]) + 2 * t * (p2[k] - q[k]) for k in (0, 1))
        m = math.hypot(dx, dy) or 1
        a = a0 + (a1 - a0) * t * 2 if t < 0.5 else a1 + (a2 - a1) * (t * 2 - 1)
        izq.append((x - dy / m * a, y + dx / m * a))
        der.append((x + dy / m * a, y - dx / m * a))
    return izq + der[::-1]


def ovalo(x, y, rx, ry, n=28):
    return [(x + rx * math.cos(2 * math.pi * i / n), y + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def unir(d, formas, fuera, dentro):
    """Funde las formas en una sola silueta. `formas` = [(puntos, color, separar)]: primero el contorno de todas y
    encima los rellenos, así solo queda tinta por fuera; `separar` añade una línea interior fina en esa forma."""
    for pts, _, _ in formas:
        d.line([*pts, *pts[:2]], fill=TINTA, width=max(2, round(2 * fuera)), joint="curve")
    for pts, color, separar in formas:
        if separar:
            d.line([*pts, *pts[:2]], fill=TINTA, width=max(1, round(2 * dentro)), joint="curve")
        d.polygon(pts, fill=color)


def oscuro(c, q=0.8):
    return tuple(int(v * q) for v in c)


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
    k = 3  # superresolución
    W, H = int(alto * 1.3) * k, int(alto * 1.42) * k
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    u = alto * k / 100  # unidad: 1 % de la altura
    cx, pie = W / 2, H - 2 * u
    f = max(2, int(1.5 * u))  # trazo fino
    r = 17 * u  # radio de la cabeza
    cuello = pie - 58 * u
    cy = cuello - r * 0.92
    hombro = cuello + 7 * u
    Q = lambda *q: [(cx + a * u, pie - b * u) for a, b in q]  # unidades desde los pies
    C = lambda *q: [(cx + a * r, cy + b * r) for a, b in q]  # unidades desde la cabeza
    ropa = _hex(p["tunica"]) if p["tunica"] else ABRIGO
    formas = []
    pon = lambda pts, color, separar=False: formas.append((pts, color, separar))

    # aureola y capucha, detrás de todo
    s = p["sombrero"]
    if s == "halo":
        pon(ovalo(cx, cy, r * 1.42, r * 1.42), ORO)
    # pies, piernas y cuerpo
    if p["tunica"]:
        for l in (-1, 1):
            pon(curva(Q((l * 3, 6), (l * 9, 6), (l * 13.5, 2.6), (l * 12, 0.6), (l * 4, 0.6))), (74, 60, 50))
    else:
        for l in (-1, 1):
            pon(miembro(*Q((l * 4, 30), (l * 6, 16), (l * 7.5, 3)), 4.4 * u, 3.4 * u, 2.7 * u), oscuro(ABRIGO, 0.72))
            pon(curva(Q((l * 5, 5), (l * 10, 5.4), (l * 14, 2.4), (l * 12.4, 0.6), (l * 5, 0.6))), (74, 60, 50))

    def brazo(ang, lado):
        a = math.radians(ang)
        codo = (cx + lado * 12 * u * math.cos(a * 0.5), hombro - 11 * u * math.sin(a * 0.5) + 5 * u)
        mano = (codo[0] + lado * 12 * u * math.cos(a), codo[1] - 12 * u * math.sin(a))
        ini = (cx + lado * 6.5 * u, hombro + 1.5 * u)
        muneca = (mano[0] - lado * 1.6 * u * math.cos(a), mano[1] + 1.6 * u * math.sin(a))
        manga = miembro(ini, codo, muneca, 5.4 * u, 4.2 * u, (4.4 if p["tunica"] else 3.4) * u)
        return manga, mano, ini

    cuerpo = (Q((-4.5, 60), (-10.5, 54.5), (-12.6, 47), (-12.2, 35), (-15, 18), (-17.6, 6.5), (-9, 4.2), (0, 3.6), (9, 4.2), (17.6, 6.5),
                (15, 18), (12.2, 35), (12.6, 47), (10.5, 54.5), (4.5, 60)) if p["tunica"] else
              Q((-4.5, 60), (-9.5, 54.5), (-11, 47), (-10, 36), (-11.6, 25), (-6, 22.6), (0, 22), (6, 22.6), (11.6, 25),
                (10, 36), (11, 47), (9.5, 54.5), (4.5, 60)))
    mi, md = brazo(p["brazo_izq"], -1), brazo(p["brazo"], 1)
    pon(ovalo(*mi[1], 3 * u, 3 * u), PERG)
    pon(mi[0], ropa, True)
    pon(curva(cuerpo), ropa)
    unir(d, formas, 1.7 * u, 0.6 * u)
    # pliegues de la ropa: insinúan el volumen sin cortar la silueta
    if p["tunica"]:
        for x0, x1 in ((-5, -8), (5, 7.5)):
            d.line(Q((x0, 27), ((x0 + x1) / 2 - 0.3, 18), (x1, 9)), fill=oscuro(ropa, 0.72), width=f, joint="curve")
    else:
        d.line(Q((0.6, 50), (0.9, 36), (0.4, 23.5)), fill=oscuro(ropa, 0.62), width=f, joint="curve")

    # objeto en la mano (debajo de los dedos) y brazo derecho
    (manga, (mx, my), ini), m = md, p["mano"]
    O = lambda *q: [(mx + a * u, my + b * u) for a, b in q]
    obj = []
    if m == "lupa":
        obj = [(miembro(*O((-1, 2), (2, -3), (5, -8)), 1.4 * u, 1.3 * u, 1.1 * u), (140, 104, 70), False)]
    elif m == "pluma":
        obj = [(curva(O((-2, 5), (2, -7), (4, -17), (11, -25), (12, -17), (8, -8), (1, 1))), BLANCO, False)]
    elif m in ("moneda", "medalla"):
        if m == "medalla":
            obj = [(O((-4, -14), (4, -14), (2, 0), (-2, 0)), CINA, False)]
        obj.append((ovalo(mx, my - 3 * u, 6 * u, 6 * u), ORO, True))
    elif m == "cetro":
        obj = [(miembro(*O((0, 14), (0, -2), (0, -18)), 1.2 * u, 1.2 * u, 1.2 * u), ORO, False), (ovalo(mx, my - 20 * u, 3 * u, 3 * u), ORO, False)]
    elif m == "riendas":
        d.arc((mx, my - 14 * u, mx + 26 * u, my + 8 * u), 20, 180, fill=(92, 74, 58), width=f)
    if obj and m not in ("moneda", "medalla"):
        unir(d, obj, 1.2 * u, 0.6 * u)
    if m == "lupa":
        d.ellipse((mx + 1 * u, my - 24 * u, mx + 18 * u, my - 7 * u), fill=(255, 255, 255, 120), outline=TINTA, width=int(2.2 * u))
        d.arc((mx + 4.4 * u, my - 20.6 * u, mx + 14.6 * u, my - 10.4 * u), 190, 260, fill=BLANCO, width=f)
    elif m == "pluma":
        d.line(O((-1, 3), (4, -9), (10.5, -23)), fill=GRIS, width=max(1, f // 2), joint="curve")
    # contorno grueso solo fuera del cuerpo: dentro, la manga se separa con una línea fina y se funde en el hombro
    dentro = Image.new("L", capa.size, 0)
    ImageDraw.Draw(dentro).polygon(curva(cuerpo), fill=255)
    lim = capa.copy()
    dl = ImageDraw.Draw(lim)
    unir(dl, [(ovalo(mx, my, 3 * u, 3 * u), PERG, False)], 0.6 * u, 0)
    dl.polygon(manga, fill=ropa)
    dl.line(manga[4:15], fill=TINTA, width=int(1.2 * u), joint="curve")  # borde de abajo y puño
    unir(d, [(ovalo(mx, my, 3 * u, 3 * u), PERG, False), (manga, ropa, True)], 1.7 * u, 0.6 * u)
    capa.paste(lim, (0, 0), dentro)
    d.polygon(ovalo(ini[0] - 1.2 * u, ini[1] + 0.4 * u, 5.2 * u, 5.6 * u), fill=ropa)
    if m in ("moneda", "medalla"):  # delante de los dedos
        unir(d, obj, 1.2 * u, 0.6 * u)

    # cabeza: orejas, pelo, barba y sombrero se funden en el mismo contorno
    formas.clear()
    if s == "monje":
        pon(curva(C((0, -1.38), (-0.7, -1.2), (-1.18, -0.6), (-1.24, 0.1), (-1.0, 0.8), (-0.62, 1.32), (0, 1.5), (0.62, 1.32),
                    (1.0, 0.8), (1.24, 0.1), (1.18, -0.6), (0.7, -1.2))), oscuro(ropa, 0.86))
    if p["corto"]:
        for l in (-1, 1):
            pon(ovalo(cx + l * r * 0.99, cy + r * 0.1, r * 0.15, r * 0.21), oscuro(PERG, 0.93))
        pon(curva(C((0, -1.2), (-0.7, -1.08), (-1.08, -0.5), (-1.08, -0.02), (-0.9, 0.08), (0, -0.3), (0.9, 0.08), (1.08, -0.02), (1.08, -0.5), (0.7, -1.08))), _hex(p["pelo"]))
    elif p["pelo"]:
        pon(curva(C((0, -1.17), (-0.75, -1.02), (-1.16, -0.4), (-1.2, 0.3), (-1.08, 0.86), (-0.7, 0.8), (0.7, 0.8), (1.08, 0.86),
                    (1.2, 0.3), (1.16, -0.4), (0.75, -1.02))), _hex(p["pelo"]))
    elif s != "monje":
        for l in (-1, 1):
            pon(ovalo(cx + l * r * 0.99, cy + r * 0.1, r * 0.15, r * 0.21), oscuro(PERG, 0.93))
    pon(curva(C((0, -1), (-0.72, -0.72), (-0.99, -0.05), (-0.88, 0.52), (-0.5, 0.88), (0, 0.99), (0.5, 0.88), (0.88, 0.52), (0.99, -0.05), (0.72, -0.72))),
        PERG, bool(p["pelo"]) or s in ("monje", "halo"))
    ox = p["mira"] * 4 * u
    if p["barba"]:
        pon(curva(C((-0.99, 0.0), (-0.98, 0.45), (-0.78, 0.92), (-0.4, 1.22), (0, 1.36), (0.4, 1.22), (0.78, 0.92), (0.98, 0.45), (0.99, 0.0),
                    (0.8, 0.26), (0.45, 0.3), (0, 0.24), (-0.45, 0.3), (-0.8, 0.26))), _hex(p["barba"]))
    if p["bufanda"]:  # firma del canal; va bajo la barbilla
        b = _hex(p["bufanda"])
        unir(d, [(curva([(cx + a * u, cuello + c * u) for a, c in ((2, 3), (8.6, 3), (9.4, 10), (8, 18), (3, 16.6), (3.6, 10))]), b, False),
                 (curva([(cx + a * u, cuello + c * u) for a, c in ((-9.6, -2), (-10, 3), (-5, 6), (0, 6.6), (5, 6), (10, 3), (9.6, -2), (0, 0))]), b, True)],
             1.5 * u, 0.6 * u)
    _sombrero(pon, s, C, cx, cy, r)
    unir(d, formas, 1.7 * u, 0.6 * u)
    if p["pelo"] and not s:  # flequillo
        d.polygon(curva(C((0, -1.12), (-0.7, -0.98), (-1.05, -0.3), (-0.72, -0.5), (-0.3, -0.66), (0.2, -0.56), (0.7, -0.5), (1.05, -0.3), (0.7, -0.98))), fill=_hex(p["pelo"]))
    if p["manchas"]:
        for dx, dy, q in ((-11, 3, 2.2), (-8, 9, 1.6), (11, 5, 2.4), (0, -5, 1.8), (-3, 13, 1.7), (12, -3, 1.5)):
            d.ellipse((cx + (dx - q) * u, cy + (dy - q) * u, cx + (dx + q) * u, cy + (dy + q) * u), fill=(190, 96, 84))
    trazo = lambda *q: d.line(curva(q)[:7 * (len(q) - 1) + 1] if len(q) > 2 else q, fill=TINTA, width=f, joint="curve")
    for l in (-1, 1):
        ex, ey = cx + l * 6 * u + ox, cy - 1 * u
        if p["ojos"] == "cerrados":
            trazo((ex - 2.4 * u, ey), (ex, ey + 1 * u), (ex + 2.4 * u, ey))
        else:
            d.ellipse((ex - 2.2 * u, ey - 2.6 * u, ex + 2.2 * u, ey + 2.6 * u), fill=TINTA)
            d.ellipse((ex - 0.2 * u, ey - 1.8 * u, ex + 1.2 * u, ey - 0.4 * u), fill=BLANCO)
        dy = {"neutras": 0, "arriba": -2.2 * u, "ceño": 1.2 * u}[p["cejas"]]
        inc = {"neutras": 0, "arriba": 0, "ceño": -1.8 * u}[p["cejas"]] * l
        trazo((ex - 3 * u, ey - 5.6 * u + dy - inc), (ex, ey - 6.5 * u + dy), (ex + 3 * u, ey - 5.6 * u + dy + inc))
    bx, by = cx + ox, cy + 8 * u
    if p["gafas"]:
        for l in (-1, 1):
            d.ellipse((cx + ox + (l * 6 - 4.6) * u, cy - 5.6 * u, cx + ox + (l * 6 + 4.6) * u, cy + 3.6 * u), outline=TINTA, width=f)
        trazo((cx + ox - 1.5 * u, cy - 1.4 * u), (cx + ox + 1.5 * u, cy - 1.4 * u))
    if p["sudor"]:
        for dx, dy in ((-13, -3), (12.4, -6), (13.4, 4)):
            unir(d, [(curva([(cx + (dx + a) * u, cy + (dy + b) * u) for a, b in ((0, -3), (1.6, 0.6), (0, 2.2), (-1.6, 0.6))]), (150, 190, 205), False)], 0.5 * u, 0)
    if p["bigote"]:
        unir(d, [(curva([(bx + a * u, by + b * u) for a, b in ((0, -2.6), (-3.4, -3.2), (-7, -0.4), (-8.6, -1), (-6, 1.6), (-2.6, 0.2), (0, -0.8),
                                                               (2.6, 0.2), (6, 1.6), (8.6, -1), (7, -0.4), (3.4, -3.2))]), _hex(p["bigote"]), False)], 0.3 * u, 0)
        by += 2.6 * u
    if p["barba"]:  # claro para que la boca se lea
        d.polygon(ovalo(bx, by + 0.4 * u, 6 * u, 3.6 * u), fill=PERG)
    if p["boca"] == "abierta":
        d.ellipse((bx - 3 * u, by - 2 * u, bx + 3 * u, by + 3 * u), fill=TINTA)
    elif p["boca"] == "sonrisa":
        d.arc((bx - 5 * u, by - 5 * u, bx + 5 * u, by + 2 * u), 20, 160, fill=TINTA, width=f)
    elif p["boca"] == "triste":
        d.arc((bx - 4 * u, by, bx + 4 * u, by + 6 * u), 200, 340, fill=TINTA, width=f)
    else:
        trazo((bx - 3.5 * u, by), (bx, by + 0.7 * u), (bx + 3.5 * u, by))
    return capa.resize((W // k, H // k), Image.LANCZOS)


def _sombrero(pon, s, C, cx, cy, r):
    """Añade el tocado a la silueta de la cabeza; el borde inferior sigue la curva de la frente."""
    banda = lambda x, a, b, color: pon(curva(C((-x, a), (-x * 0.55, a - 0.1), (0, a - 0.14), (x * 0.55, a - 0.1), (x, a), (x, b), (x * 0.55, b - 0.1),
                                               (0, b - 0.14), (-x * 0.55, b - 0.1), (-x, b))), color, True)
    bola = lambda x, y, q, color, sep=True: pon(ovalo(cx + x * r, cy + y * r, q * r, q * r), color, sep)
    if s == "chistera":
        pon(curva(C((-0.62, -0.8), (-0.64, -1.4), (-0.68, -1.9), (0, -1.96), (0.68, -1.9), (0.64, -1.4), (0.62, -0.8))), TINTA)
        banda(1.05, -0.78, -0.62, TINTA)
    elif s == "detective":
        pon(curva(C((-0.98, -0.52), (-0.86, -1.1), (-0.4, -1.42), (0, -1.48), (0.4, -1.42), (0.86, -1.1), (0.98, -0.52), (0, -0.72))), (140, 112, 78), True)
        for l in (-1, 1):
            pon(curva(C((l * 0.72, -0.72), (l * 1.1, -0.66), (l * 1.42, -0.42), (l * 0.95, -0.44))), (110, 88, 62), True)
        bola(0, -1.5, 0.1, (110, 88, 62))
    elif s == "gorra":
        pon(curva(C((-0.98, -0.5), (-0.9, -1.05), (-0.4, -1.34), (0.3, -1.3), (0.86, -1.0), (0.98, -0.5), (0, -0.7))), (110, 101, 83), True)
        pon(curva(C((0.3, -0.68), (0.95, -0.72), (1.45, -0.5), (0.95, -0.48))), TINTA)
    elif s == "curia":  # birreta
        pon(curva(C((-0.86, -0.5), (-0.92, -1.0), (-0.84, -1.38), (-0.4, -1.28), (0, -1.4), (0.4, -1.28), (0.84, -1.38), (0.92, -1.0), (0.86, -0.5), (0, -0.7))), CINA, True)
        bola(0, -1.42, 0.12, CINA)
    elif s == "birrete":  # bonete blando de humanista
        pon(curva(C((-0.95, -0.6), (-1.16, -1.0), (-0.9, -1.36), (-0.2, -1.46), (0.6, -1.42), (1.12, -1.2), (1.18, -0.86), (0.95, -0.6), (0, -0.74))), (122, 45, 42), True)
        banda(1.0, -0.72, -0.5, (94, 32, 30))
    elif s == "corona":
        pon(C((-0.84, -0.62), (-0.98, -1.36), (-0.52, -1.08), (0, -1.58), (0.52, -1.08), (0.98, -1.36), (0.84, -0.62)), ORO, True)
        banda(0.86, -0.78, -0.52, (212, 172, 92))
        for x, y in ((-0.98, -1.4), (0, -1.62), (0.98, -1.4)):
            bola(x, y, 0.09, ORO, False)
        for x, y in ((-0.46, -0.75), (0, -0.79), (0.46, -0.75)):
            bola(x, y, 0.07, CINA, False)
    elif s == "tiara":  # phrygium: gorro alto y blanco con banda dorada
        pon(curva(C((-0.86, -0.6), (-0.84, -1.1), (-0.56, -1.66), (0, -2.04), (0.56, -1.66), (0.84, -1.1), (0.86, -0.6), (0, -0.74))), BLANCO, True)
        banda(0.88, -0.78, -0.5, ORO)
    elif s == "mitra":
        pon(curva(C((-0.84, -0.6), (-0.86, -1.1), (-0.52, -1.62), (0, -2.0), (0.52, -1.62), (0.86, -1.1), (0.84, -0.6), (0, -0.74))), (217, 203, 176), True)
        pon(C((-0.07, -1.84), (0.07, -1.84), (0.08, -0.8), (-0.08, -0.8)), CINA)
        banda(0.86, -0.76, -0.52, CINA)
    elif s == "bicornio":
        pon(curva(C((-1.5, -0.62), (-1.1, -1.12), (-0.5, -1.6), (0, -1.72), (0.5, -1.6), (1.1, -1.12), (1.5, -0.62), (0.7, -0.62), (0, -0.7), (-0.7, -0.62))), (52, 50, 62), True)
        bola(0.42, -1.12, 0.17, BLANCO)
        bola(0.42, -1.12, 0.09, CINA, False)
    elif s == "samurai":
        for l in (-1, 1):
            pon(curva(C((l * 0.12, -1.2), (l * 0.5, -1.5), (l * 0.72, -2.1), (l * 0.32, -1.72), (0, -1.46))), ORO)
        pon(curva(C((-1.22, -0.36), (-0.98, -0.98), (-0.5, -1.32), (0, -1.42), (0.5, -1.32), (0.98, -0.98), (1.22, -0.36), (0.7, -0.6), (0, -0.7), (-0.7, -0.6))), (70, 66, 76), True)
        bola(0, -1.16, 0.13, ORO)
    elif s in ("turbante", "turbante_pluma"):  # un solo volumen con pliegues
        pon(curva(C((-0.3, -1.3), (-0.26, -1.86), (0, -2.0), (0.26, -1.86), (0.3, -1.3))), CINA)
        if s == "turbante_pluma":
            pon(curva(C((0.3, -1.3), (0.5, -2.0), (0.96, -2.3), (0.86, -1.8), (0.5, -1.2))), BLANCO, True)
        pon(curva(C((-0.98, -0.42), (-1.26, -0.8), (-1.14, -1.3), (-0.66, -1.6), (0, -1.68), (0.66, -1.6), (1.14, -1.3), (1.26, -0.8), (0.98, -0.42),
                    (0.5, -0.6), (0, -0.66), (-0.5, -0.6))), BLANCO, True)
        for x0, y0, x1, y1, x2, y2 in ((-1.1, -0.84, -0.3, -1.1, 0.5, -1.56), (-0.7, -0.62, 0.2, -0.86, 1.02, -1.3)):
            pon(miembro(*C((x0, y0), (x1, y1), (x2, y2)), 0.012 * r, 0.03 * r, 0.012 * r), (196, 188, 172))
        if s == "turbante_pluma":
            bola(0.42, -1.12, 0.12, CINA)
    elif s == "boina":  # gorra blanda del siglo XV
        pon(curva(C((-0.96, -0.52), (-1.2, -0.86), (-0.96, -1.24), (-0.2, -1.36), (0.7, -1.3), (1.2, -1.02), (1.1, -0.66), (0.96, -0.52), (0, -0.7))), (58, 50, 56), True)
    elif s == "gorro":  # de marinero
        pon(curva(C((-0.97, -0.46), (-0.94, -1.0), (-0.5, -1.4), (0.2, -1.5), (0.9, -1.32), (1.3, -0.94), (1.16, -0.8), (0.96, -0.9), (0.97, -0.46), (0, -0.66))), CINA, True)
        banda(0.99, -0.62, -0.42, (120, 32, 28))
    elif s == "fieltro":
        pon(curva(C((-0.8, -0.66), (-0.78, -1.2), (-0.56, -1.56), (0, -1.46), (0.56, -1.56), (0.78, -1.2), (0.8, -0.66), (0, -0.8))), (124, 108, 84), True)
        banda(0.82, -0.86, -0.64, TINTA)
        pon(curva(C((-1.44, -0.62), (-0.8, -0.74), (0, -0.82), (0.8, -0.74), (1.44, -0.62), (0.8, -0.5), (0, -0.58), (-0.8, -0.5))), (124, 108, 84), True)
    elif s == "capitan":
        pon(curva(C((-0.9, -0.7), (-1.16, -1.1), (-0.7, -1.42), (0, -1.5), (0.7, -1.42), (1.16, -1.1), (0.9, -0.7), (0, -0.86))), BLANCO, True)
        banda(0.94, -0.78, -0.56, (52, 60, 84))
        pon(curva(C((-0.7, -0.6), (0, -0.7), (0.7, -0.6), (0.5, -0.38), (0, -0.32), (-0.5, -0.38))), TINTA)
        bola(0, -1.04, 0.13, ORO)
    elif s == "laurel":
        banda(0.95, -0.66, -0.54, (72, 90, 62))
        for l in (-1, 1):
            for a in (8, 27, 46, 65, 82):
                t = math.radians(a)
                x, y = l * 0.98 * math.cos(t), -0.52 - 0.5 * math.sin(t)
                pon(curva(C((x, y + 0.12), (x + l * 0.17, y), (x + l * 0.1, y - 0.24), (x - l * 0.08, y - 0.08))), (91, 110, 79), True)


def dibujar(img, x, y, alto, pose=None):
    """(x, y) = punto entre los pies; alto = altura total en px."""
    capa = figura(alto, pose)
    img.paste(capa, (int(x - capa.width / 2), int(y - capa.height)), capa)
