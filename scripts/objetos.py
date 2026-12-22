"""Objetos y escenarios dibujados por código para el formato "Palimpsesto animado" (rótulo ANIMACIÓN).

`objeto(nombre, alto, **op)` devuelve un sprite RGBA. Cada dibujo se hace en un lienzo de 100 unidades de alto
(ancho propio) a 2×. Son esquemas: no reproducen ningún objeto histórico concreto.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from personaje import BLANCO, CINA, GRIS, ORO, PERG, TINTA

RAIZ = Path(__file__).resolve().parent.parent
SERIF = str(RAIZ / "canales/palimpsesto/fuentes/CormorantGaramond[wght].ttf")
MADERA, PIEDRA = (140, 104, 70), (190, 180, 160)


def serif(tam, peso=650):
    f = ImageFont.truetype(SERIF, max(8, int(tam)))
    f.set_variation_by_axes([peso])
    return f


class L:
    """Lienzo en unidades: 100 de alto, `ancho` de ancho."""
    def __init__(self, ancho, alto_px):
        self.u = alto_px * 2 / 100
        self.im = Image.new("RGBA", (int(ancho * self.u), int(100 * self.u)), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)
        self.g = max(2, int(1.5 * self.u))

    def e(self, *p):
        return [v * self.u for v in p]

    def rect(self, x0, y0, x1, y1, fill, r=0, w=1, borde=TINTA):
        self.d.rounded_rectangle(self.e(x0, y0, x1, y1), int(r * self.u), fill=fill, outline=borde, width=int(self.g * w))

    def poli(self, pts, fill, w=1):
        self.d.polygon([(x * self.u, y * self.u) for x, y in pts], fill=fill, outline=TINTA, width=int(self.g * w))

    def elip(self, x0, y0, x1, y1, fill, w=1):
        self.d.ellipse(self.e(x0, y0, x1, y1), fill=fill, outline=TINTA, width=int(self.g * w))

    def lin(self, pts, fill=TINTA, w=1):
        self.d.line([(x * self.u, y * self.u) for x, y in pts], fill=fill, width=max(1, int(self.g * w)), joint="curve")

    def txt(self, x, y, t, tam, fill=TINTA, peso=700):
        self.d.multiline_text((x * self.u, y * self.u), t, font=serif(tam * self.u, peso), fill=fill, anchor="mm", align="center", spacing=int(self.u))


def _mesa(op):
    l = lambda h: L(170, h)
    def f(c):
        c.rect(5, 52, 165, 62, MADERA, 1)
        c.rect(16, 62, 24, 99, MADERA); c.rect(146, 62, 154, 99, MADERA)
        c.rect(138, 28, 146, 48, BLANCO); c.rect(132, 47, 152, 52, ORO, 1)   # vela
        c.d.ellipse(c.e(136, 10, 148, 29), fill=(232, 178, 84)); c.d.ellipse(c.e(139.5, 17, 144.5, 28), fill=BLANCO)
        c.poli([(30, 52), (44, 26), (112, 26), (120, 52)], PERG)             # pergamino sobre la mesa
        for k in range(5):
            y = 31 + k * 4
            c.lin([(47 - k * 2, y), (108 + k * 1.4, y)], CINA if k == 2 else GRIS, 0.6)
    return l, f


def _pergamino(op):
    n = op.get("lineas", 9)
    def f(c):
        c.rect(10, 8, 70, 92, PERG)
        c.rect(5, 3, 75, 12, (217, 203, 176), 4); c.rect(5, 88, 75, 97, (217, 203, 176), 4)
        for k in range(n):
            y = 20 + k * 62 / n
            c.lin([(17, y), (63 - (k * 7) % 12, y)], CINA if k == op.get("resalta", -1) else GRIS, 0.8)
        if op.get("texto"):
            c.d.rectangle(c.e(14, 38, 66, 62), fill=PERG)
            c.txt(40, 50, op["texto"], op.get("tam", 11), CINA)
    return (lambda h: L(80, h)), f


def _moneda(op):
    def f(c):
        c.elip(2, 2, 98, 98, ORO, 1.4); c.elip(10, 10, 90, 90, (212, 172, 92), 0.7)
        c.poli([(38, 62), (36, 42), (44, 28), (58, 28), (64, 40), (68, 48), (63, 51), (62, 60), (54, 62)], (196, 154, 74), 0.8)  # perfil genérico
        c.lin([(38, 34), (62, 34)], CINA, 1.6)
        c.txt(50, 74, op.get("texto", "CONCORDIA\nORBIS"), 10)
    return (lambda h: L(100, h)), f


def _balanza(op):
    a = math.radians(op.get("ang", 0))
    izq, der = op.get("izq", ""), op.get("der", "")
    def f(c):
        c.rect(66, 18, 70, 90, MADERA); c.rect(48, 90, 88, 97, MADERA, 2); c.elip(63, 12, 73, 22, ORO)
        dx, dy = 46 * math.cos(a), 46 * math.sin(a)
        p1, p2 = (68 - dx, 20 + dy), (68 + dx, 20 - dy)
        c.lin([p1, p2], TINTA, 2)
        for (x, y), t in ((p1, izq), (p2, der)):
            c.lin([(x, y), (x - 13, y + 30)], TINTA, 0.6); c.lin([(x, y), (x + 13, y + 30)], TINTA, 0.6)
            c.d.chord(c.e(x - 17, y + 20, x + 17, y + 42), 0, 180, fill=ORO, outline=TINTA, width=c.g)
            c.txt(x, y + 47, t, 8)
    return (lambda h: L(136, h)), f


def _imprenta(op):
    def f(c):
        c.rect(18, 6, 28, 97, MADERA); c.rect(92, 6, 102, 97, MADERA); c.rect(12, 4, 108, 15, MADERA)
        c.rect(56, 15, 64, 44, PIEDRA); c.lin([(38, 32), (84, 26)], TINTA, 2.4)
        c.rect(36, 44, 84, 52, TINTA); c.rect(28, 66, 128, 74, MADERA)
        c.rect(42, 60, 80, 66, BLANCO); c.rect(92, 60, 124, 66, PERG)
        for k in range(4):
            c.poli([(116, 56 - k * 3), (146, 56 - k * 3), (150, 60 - k * 3), (120, 60 - k * 3)], BLANCO, 0.5)
    return (lambda h: L(155, h)), f


def _cabra(op):
    def f(c):
        lana = (226, 217, 200)
        for x in (38, 50, 86, 98):
            c.rect(x, 66, x + 6, 96, lana)
        c.elip(28, 36, 110, 76, lana)
        c.poli([(104, 46), (118, 34), (107, 56)], lana)
        c.poli([(34, 56), (16, 34), (14, 22), (30, 18), (44, 40)], lana)
        c.elip(4, 14, 36, 40, lana)
        c.lin([(24, 15), (30, 4), (40, 2)], TINTA, 2); c.lin([(18, 14), (22, 4), (31, 0.8)], TINTA, 2)
        c.poli([(10, 37), (20, 38), (12, 58)], CINA if op.get("barba") else GRIS)
        c.d.ellipse(c.e(14, 22, 18, 27), fill=TINTA); c.lin([(5, 32), (12, 33)], TINTA, 0.8)
        c.poli([(32, 20), (46, 22), (34, 28)], lana)
        if op.get("olor"):
            for k in range(3):
                x = 60 + k * 16
                c.lin([(x + 3 * math.sin(i * 0.9), 30 - i * 2.6) for i in range(9)], (150, 160, 90), 0.9)
    return (lambda h: L(124, h)), f


def _libro(op):
    col = op.get("color", "#7A3B2E")
    def f(c):
        c.rect(6, 4, 72, 96, col, 3); c.rect(6, 4, 16, 96, TINTA, 3)
        c.rect(22, 14, 66, 86, None, 1, 0.6, ORO)
        c.txt(44, 48, op.get("texto", ""), op.get("tam", 9), PERG)
    return (lambda h: L(78, h)), f


def _carta(op):
    def f(c):
        c.rect(4, 14, 146, 92, PERG, 2)
        c.lin([(4, 16), (75, 60), (146, 16)], TINTA, 1)
        c.elip(63, 48, 87, 72, CINA)
        c.txt(75, 82, op.get("texto", ""), 10)
    return (lambda h: L(150, h)), f


def _palacio(op):
    def f(c):
        c.poli([(8, 34), (75, 6), (142, 34)], PIEDRA); c.rect(12, 34, 138, 92, (214, 203, 180)); c.rect(6, 92, 144, 98, PIEDRA)
        for k in range(6):
            x = 20 + k * 20
            c.rect(x, 40, x + 7, 92, BLANCO)
        c.rect(66, 60, 84, 92, TINTA, 6)
        c.txt(75, 24, op.get("texto", ""), 9)
    return (lambda h: L(150, h)), f


def _caballo(op):
    def f(c):
        b = BLANCO
        c.lin([(24, 44), (10, 60), (12, 74)], TINTA, 2.4)
        for x in (32, 44, 92, 104):
            c.rect(x, 60, x + 7, 97, b)
        c.elip(22, 34, 116, 72, b)
        c.poli([(98, 48), (122, 12), (134, 14), (150, 30), (146, 38), (130, 34), (116, 62)], b)
        c.poli([(122, 12), (124, 2), (131, 12)], b); c.lin([(120, 14), (108, 34), (102, 42)], TINTA, 2.4)
        c.d.ellipse(c.e(132, 19, 136, 24), fill=TINTA)
        c.poli([(48, 34), (90, 34), (94, 66), (44, 66)], (240, 232, 214)); c.lin([(46, 60), (92, 60)], CINA, 1.5)  # gualdrapa blanca
    return (lambda h: L(156, h)), f


def _carpeta(op):
    def f(c):
        c.poli([(6, 16), (52, 16), (60, 24), (144, 24), (144, 94), (6, 94)], (200, 170, 116)); c.rect(6, 32, 144, 94, (214, 186, 134), 1)
        c.rect(34, 46, 116, 80, BLANCO); c.txt(75, 63, op.get("texto", "CASO"), op.get("tam", 11), CINA)
    return (lambda h: L(150, h)), f


def _cruz_no(op):
    def f(c):
        c.lin([(12, 12), (88, 88)], CINA, 7); c.lin([(88, 12), (12, 88)], CINA, 7)
    return (lambda h: L(100, h)), f


def _ventana(op):
    def f(c):
        c.d.pieslice(c.e(8, 4, 72, 68), 180, 360, fill=(45, 56, 88), outline=TINTA, width=c.g * 2)
        c.d.rectangle(c.e(8, 36, 72, 96), fill=(45, 56, 88)); c.lin([(8, 36), (8, 96), (72, 96), (72, 36)], TINTA, 2)
        c.d.ellipse(c.e(44, 20, 60, 36), fill=(240, 228, 190))
        c.lin([(40, 5), (40, 96)], TINTA, 1.4); c.lin([(8, 52), (72, 52)], TINTA, 1.4)
    return (lambda h: L(80, h)), f


def _nube(op):
    def f(c):
        b = (250, 246, 236, 235)
        for caja in ((10, 34, 70, 86), (44, 12, 120, 82), (100, 28, 170, 86), (30, 46, 150, 94)):
            c.d.ellipse(c.e(*caja), fill=b)
    return (lambda h: L(180, h)), f


def _pregunta(op):
    def f(c):
        c.txt(35, 46, op.get("texto", "?"), 110, CINA)
    return (lambda h: L(70, h)), f


def _pecera(op):
    def f(c):  # pila bautismal
        c.d.chord(c.e(6, 0, 114, 84), 0, 180, fill=PIEDRA, outline=TINTA, width=c.g * 2)
        c.elip(6, 30, 114, 54, (140, 170, 186)); c.rect(52, 82, 68, 92, PIEDRA); c.rect(36, 91, 84, 98, PIEDRA)
    return (lambda h: L(120, h)), f


OBJ = {"mesa": _mesa, "pergamino": _pergamino, "moneda": _moneda, "balanza": _balanza, "imprenta": _imprenta, "cabra": _cabra,
       "libro": _libro, "carta": _carta, "palacio": _palacio, "caballo": _caballo, "carpeta": _carpeta, "no": _cruz_no,
       "ventana": _ventana, "nube": _nube, "signo": _pregunta, "pila": _pecera}


@lru_cache(maxsize=300)
def _objeto(nombre, alto, op):
    lienzo, f = OBJ[nombre](json.loads(op))
    c = lienzo(alto)
    f(c)
    return c.im.resize((c.im.width // 2, c.im.height // 2), Image.LANCZOS)


def objeto(nombre, alto, **op):
    return _objeto(nombre, int(alto), json.dumps(op, sort_keys=True))


def mapa(ancho, alto, bbox):
    """Costa real (Natural Earth, dominio público) en trazo de tinta. Devuelve (sprite, proyectar(lon, lat))."""
    lon0, lat0, lon1, lat1 = bbox
    k = 2
    cos = math.cos(math.radians((lat0 + lat1) / 2))
    esc = min(ancho / ((lon1 - lon0) * cos), alto / (lat1 - lat0))
    w, h = int((lon1 - lon0) * cos * esc), int((lat1 - lat0) * esc)
    pr = lambda lo, la: ((lo - lon0) * cos * esc, (lat1 - la) * esc)
    im = Image.new("RGBA", (w * k, h * k), (203, 211, 206, 255))
    d = ImageDraw.Draw(im)
    for p in json.loads((RAIZ / "canales/palimpsesto/datos/mediterraneo.json").read_text(encoding="utf-8"))["poligonos"]:
        pts = [(x * k, y * k) for x, y in (pr(*q) for q in p["p"])]
        d.polygon(pts, fill=(203, 211, 206) if p["hueco"] else PERG, outline=TINTA, width=5)
    d.rectangle((0, 0, w * k - 1, h * k - 1), outline=TINTA, width=8)
    return im.resize((w, h), Image.LANCZOS), pr
