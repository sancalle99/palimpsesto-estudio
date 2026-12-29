"""Objetos y escenarios dibujados por código para el formato "Palimpsesto animado" (rótulo ANIMACIÓN).

`objeto(nombre, alto, **op)` devuelve un sprite RGBA. Cada dibujo se hace en un lienzo de 100 unidades de alto
(ancho propio) a 2×. Son esquemas: no reproducen ningún objeto histórico concreto.
"""
import json
import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from personaje import BLANCO, CINA, GRIS, ORO, PERG, TINTA, curva, miembro, oscuro, unir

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

    def unir(self, formas):
        """Funde las formas (puntos en unidades, color, separar) en una sola silueta."""
        unir(self.d, [([(x * self.u, y * self.u) for x, y in p], c, s) for p, c, s in formas], 1.35 * self.u, 0.5 * self.u)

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
        perfil = curva([(39, 63), (36, 48), (37, 36), (45, 28), (56, 28), (62.5, 35), (63, 41), (67.5, 48), (63.5, 50.5), (63.5, 55), (61, 59), (55, 59.5), (54, 63)])  # genérico
        c.unir([([(x, y - 4) for x, y in perfil], (196, 154, 74), False)])
        c.lin([(38, 30), (61.5, 30)], CINA, 1.6)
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
        lana, atras, cuerno, pezuna = (226, 217, 200), (200, 190, 172), (150, 132, 104), (92, 80, 70)
        pata = lambda a, b, p, col, g: [(miembro(a, b, p, g, g * 0.5, 2.5), col, False),
                                        ([(p[0] - 3, p[1] - 2), (p[0] + 3, p[1] - 2), (p[0] + 3.8, p[1] + 4), (p[0] - 3.8, p[1] + 4)], pezuna, False)]
        barba = CINA if op.get("barba") else (176, 166, 148)
        c.unir([
            *pata((50, 62), (52, 78), (50, 92), atras, 6), *pata((90, 60), (95, 77), (90, 92), atras, 8),
            (miembro((22, 17), (24, 7), (33, 3.4), 2.6, 1.9, 0.6), oscuro(cuerno, 0.85), False),
            (curva([(106, 46), (111, 38), (118, 33), (117, 41), (111, 51)]), lana, False),
            (curva([(9, 36), (20, 38), (18, 48), (12, 58), (11, 47)]), barba, False),
            # cabeza, cuello y cuerpo: un solo trazo
            (curva([(4.5, 31), (10, 24), (18, 16.5), (27, 16), (34, 23), (40, 32), (50, 37), (68, 39), (88, 37), (102, 39), (110, 47), (110, 58),
                    (103, 68), (88, 71), (68, 74), (48, 71), (36, 63), (30, 52), (25, 43), (17, 39.5), (8, 38)]), lana, True),
            *pata((41, 62), (38, 78), (40, 92), lana, 6.5), *pata((101, 57), (106, 77), (101, 92), lana, 9.5),
            (miembro((27, 18), (31, 7), (42, 5), 2.9, 2.1, 0.6), cuerno, True),
            (curva([(31, 21), (38, 19), (47, 24), (40, 28), (33, 26)]), atras, True),
        ])
        for x, y in ((55, 48), (70, 52), (85, 47), (62, 61), (79, 62), (47, 57)):  # mechones
            c.lin(curva([(x, y), (x + 3, y + 3), (x + 7, y), (x + 3, y + 3)])[:15], oscuro(lana, 0.72), 0.7)
        c.d.ellipse(c.e(16, 22, 20, 27), fill=TINTA); c.d.ellipse(c.e(16.6, 22.8, 18, 24.2), fill=BLANCO)
        c.lin([(6, 33.5), (10, 34.8), (14, 34)], TINTA, 0.7); c.d.ellipse(c.e(6.4, 28.6, 8, 30.2), fill=TINTA)
        if op.get("olor"):
            for k in range(3):
                x = 60 + k * 16
                c.lin([(x + 3 * math.sin(i * 0.225), 30 - i * 0.65) for i in range(33)], (150, 160, 90), 0.9)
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
        b, atras, crin, casco = (206, 190, 164), (180, 164, 140), (92, 80, 74), (92, 80, 70)
        pata = lambda a, m, p, col, g: [(miembro(a, m, p, g, g * 0.48, 2.6), col, False),
                                        ([(p[0] - 3, p[1] - 2), (p[0] + 3, p[1] - 2), (p[0] + 4.4, p[1] + 4), (p[0] - 3.8, p[1] + 4)], casco, False)]
        c.unir([
            *pata((44, 58), (41, 77), (45, 93), atras, 8), *pata((96, 58), (98, 76), (95, 93), atras, 7),
            (curva([(26, 42), (17, 44), (9, 56), (8, 74), (13, 80), (17, 66), (24, 55)]), crin, False),
            (curva([(118, 8), (106, 13), (97, 24), (92, 36), (100, 40), (112, 26), (122, 14)]), crin, False),
            (curva([(121, 11), (123, 2.4), (130, 10)]), atras, False),
            # cabeza, cuello y cuerpo: un solo trazo
            (curva([(150, 30), (148, 38), (140, 39.5), (131, 35), (124, 42), (119, 54), (110, 65), (94, 69), (74, 71), (52, 69), (34, 68), (23, 59), (22, 45),
                    (32, 36), (50, 36), (72, 39), (90, 37), (102, 28), (111, 16), (121, 9), (131, 11), (141, 20)]), b, True),
            *pata((34, 56), (28, 77), (33, 93), b, 10), *pata((107, 57), (111, 76), (108, 93), b, 8),
            (curva([(50, 35), (70, 38), (90, 36), (94, 50), (93, 64), (70, 67), (46, 64), (47, 50)]), BLANCO, True),  # gualdrapa blanca
        ])
        c.lin(curva([(47, 59), (70, 62), (93, 59), (70, 62)])[:15], CINA, 1.5)
        c.d.ellipse(c.e(131, 18, 135, 23), fill=TINTA); c.d.ellipse(c.e(145, 29.4, 146.8, 31.2), fill=TINTA)
        c.lin([(149, 35), (143, 35.4)], TINTA, 0.7)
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


# ---- PAL-2026-003: mar, mapas y animales, cada uno en una sola silueta
def _barco(op):
    col = op.get("vela", "#FAF6EC")
    col = tuple(int(col[i:i + 2], 16) for i in (1, 3, 5))
    def f(c):
        c.unir([
            (miembro((40, 12), (40, 44), (40, 76), 1.2, 1.3, 1.5), MADERA, False), (miembro((74, 4), (74, 40), (74, 76), 1.3, 1.5, 1.7), MADERA, False),
            (miembro((104, 22), (105, 48), (106, 74), 1, 1.1, 1.3), MADERA, False),
            (curva([(74, 5), (86, 3.5), (93, 6), (86, 8.5), (74, 9)]), CINA, False),
            (curva([(28, 18), (42, 20), (54, 18), (59, 36), (55, 54), (40, 51), (26, 54), (30, 36)]), col, True),
            (curva([(58, 11), (76, 13), (94, 11), (100, 34), (95, 58), (76, 54), (57, 58), (62, 34)]), col, True),
            (curva([(105, 26), (120, 48), (127, 63), (114, 60), (104, 62)]), col, True),
            (curva([(8, 60), (22, 64), (24, 72), (60, 76), (104, 73), (112, 62), (136, 56), (132, 72), (122, 90), (98, 96), (50, 96), (26, 90), (14, 76)]), MADERA, True),
        ])
        c.lin(curva([(18, 79), (60, 85), (124, 78), (60, 85)])[:15], oscuro(MADERA, 0.6), 1)
        if op.get("cruz"):
            c.lin([(77, 22), (77, 48)], CINA, 2.4); c.lin([(66, 34), (88, 34)], CINA, 2.4)
        if op.get("luna"):
            c.unir([(curva([(82, 24), (70, 25), (66, 35), (71, 45), (83, 45), (76, 41), (73.5, 35), (76, 28)]), CINA, False)])
    return (lambda h: L(142, h)), f


def _pez(op):
    def f(c):
        piel, panza = (92, 104, 112), (190, 196, 190)
        c.unir([
            (curva([(150, 62), (166, 46), (182, 40), (176, 60), (184, 80), (166, 76)]), piel, False),
            (curva([(84, 40), (98, 28), (112, 42)]), oscuro(piel, 0.85), False),
            (curva([(6, 68), (12, 50), (32, 40), (64, 37), (100, 41), (134, 52), (158, 60), (158, 70), (132, 82), (96, 92), (54, 94), (22, 86)]), piel, False),
            (curva([(10, 76), (40, 80), (80, 84), (130, 78), (100, 89), (54, 92), (24, 85)]), panza, False),
            (curva([(66, 74), (84, 78), (92, 90), (76, 88)]), oscuro(piel, 0.85), True),
        ])
        c.lin(curva([(6, 70), (20, 74), (36, 70), (20, 74)])[:15], TINTA, 1.4)
        c.d.ellipse(c.e(27, 52, 37, 63), fill=BLANCO, outline=TINTA, width=c.g); c.d.ellipse(c.e(30, 55, 35, 61), fill=TINTA)
        c.lin([(25, 49), (38, 46)], TINTA, 1.4)
        if op.get("fuego"):
            c.unir([(miembro((62, 36), (72, 34), (84, 37), 2, 2.2, 2), MADERA, False), (miembro((64, 33), (74, 36), (84, 34), 2, 2.2, 2), MADERA, False),
                    (curva([(64, 34), (62, 22), (69, 16), (72, 3), (79, 15), (85, 22), (83, 34), (74, 37)]), (214, 106, 46), True),
                    (curva([(69, 34), (68, 26), (73, 17), (78, 26), (78, 34)]), (240, 190, 92), False)])
    return (lambda h: L(192, h)), f


def _loro(op):
    def f(c):
        v, rojo, azul = (78, 122, 82), CINA, (62, 92, 120)
        c.unir([
            (curva([(38, 66), (46, 68), (49, 93), (42, 94), (34, 82)]), rojo, False),
            (curva([(30, 64), (40, 68), (39, 91), (31, 89), (27, 78)]), azul, False),
            (curva([(16, 20), (22, 8), (36, 4), (48, 11), (53, 28), (56, 48), (50, 66), (38, 74), (26, 66), (21, 50), (21, 36)]), v, True),
            (curva([(24, 18), (16, 16), (8, 22), (8, 32), (12, 34), (14, 28), (23, 30)]), ORO, True),
            (curva([(34, 34), (50, 32), (57, 48), (52, 70), (42, 66), (35, 50)]), azul, True),
            (curva([(37, 34), (50, 33), (54, 42), (38, 43)]), rojo, False),
        ])
        c.d.ellipse(c.e(25, 14, 35, 24), fill=BLANCO); c.d.ellipse(c.e(27, 16, 32.5, 22), fill=TINTA)
        c.lin([(4, 75), (62, 75)], MADERA, 2.6); c.lin([(31, 70), (30, 77)], TINTA, 1.4); c.lin([(38, 72), (38, 78)], TINTA, 1.4)
    return (lambda h: L(66, h)), f


def _tocado(op):
    def f(c):
        cols = [(78, 122, 82), CINA, (62, 92, 120), ORO, CINA, ORO, (62, 92, 120), CINA, (78, 122, 82)]
        fs = []
        for k, col in enumerate(cols):
            a = math.radians(170 - k * 20)
            x, y = 70 + 62 * math.cos(a), 78 - 70 * math.sin(a)
            ux, uy, bx, by = math.cos(a), -math.sin(a), 70 + 20 * math.cos(a), 82 - 14 * math.sin(a)
            q = lambda t, l: (bx + (x - bx) * t - uy * l, by + (y - by) * t + ux * l)
            fs.append((curva([q(0, 0), q(0.25, 4), q(0.6, 7.5), q(0.88, 5.5), q(1, 0), q(0.88, -5.5), q(0.6, -7.5), q(0.25, -4)]), col, True))
        c.unir(fs + [(curva([(36, 74), (70, 66), (104, 74), (106, 90), (70, 82), (34, 90)]), (150, 104, 62), True)])
    return (lambda h: L(140, h)), f


def _piedra(op):
    def f(c):
        c.unir([(curva([(14, 44), (24, 20), (56, 10), (92, 18), (108, 44), (100, 74), (66, 88), (30, 80)]), (56, 56, 66), False),
                (curva([(28, 42), (38, 26), (58, 20), (76, 24), (56, 32), (40, 46)]), (104, 104, 116), False)])
    return (lambda h: L(122, h)), f


def _serpiente(op):
    def f(c):
        v, o = (106, 122, 70), (74, 88, 50)
        borde = [(18, 26), (26, 42), (44, 46), (62, 40), (76, 54), (66, 70), (44, 72), (34, 84), (56, 92), (92, 88), (124, 90), (146, 80)]
        izq, der = [], []
        for i, (x, y) in enumerate(borde):  # cuerpo de grosor variable, un solo trazo
            (x0, y0), (x1, y1) = borde[max(0, i - 1)], borde[min(len(borde) - 1, i + 1)]
            m = math.hypot(x1 - x0, y1 - y0); g = 6.2 * (1 - 0.8 * max(0, i - 7) / 4)
            izq.append((x - (y1 - y0) / m * g, y + (x1 - x0) / m * g)); der.append((x + (y1 - y0) / m * g, y - (x1 - x0) / m * g))
        c.unir([(miembro((9, 24), (6, 26), (3.5, 23), 0.6, 0.5, 0.4), CINA, False), (curva(izq + der[::-1]), v, False),
                (curva([(6, 22), (12, 12), (26, 12), (32, 22), (26, 32), (14, 31)]), v, False)])
        for x, y in borde[2:11]:
            c.d.ellipse(c.e(x - 2.4, y - 2, x + 2.4, y + 2), fill=o)
        c.d.ellipse(c.e(13, 16, 20, 23), fill=BLANCO); c.d.ellipse(c.e(14, 17.4, 18, 22), fill=TINTA)
    return (lambda h: L(152, h)), f


def _sol(op):
    def f(c):
        rayos = [(50 + (47 if k % 2 == 0 else 33) * math.cos(math.pi * k / 12), 50 + (47 if k % 2 == 0 else 33) * math.sin(math.pi * k / 12)) for k in range(24)]
        c.unir([(rayos, (226, 152, 62), False), (curva([(50 + 26 * math.cos(math.pi * k / 6), 50 + 26 * math.sin(math.pi * k / 6)) for k in range(12)]), (240, 190, 92), False)])
        for x in (41, 59):
            c.d.ellipse(c.e(x - 2.6, 43, x + 2.6, 49), fill=TINTA)
        c.lin(curva([(40, 56), (50, 62), (60, 56), (50, 62)])[:15], TINTA, 1.2)
    return (lambda h: L(100, h)), f


def _pinguino(op):
    def f(c):
        n, b = (52, 54, 68), BLANCO
        c.unir([
            (curva([(24, 92), (36, 90), (38, 97), (18, 98)]), ORO, False), (curva([(46, 90), (58, 92), (64, 98), (44, 97)]), ORO, False),
            (curva([(16, 42), (7, 58), (6, 72), (13, 70), (20, 58)]), n, False), (curva([(66, 42), (80, 46), (90, 40), (82, 58), (64, 58)]), n, False),
            (curva([(41, 3), (28, 8), (24, 22), (22, 34), (14, 50), (13, 74), (24, 91), (41, 94), (58, 91), (69, 74), (68, 50), (60, 34), (58, 22), (54, 8)]), n, False),
            (curva([(41, 40), (28, 46), (22, 62), (25, 80), (41, 89), (57, 80), (60, 62), (54, 46)]), b, False),
            (curva([(41, 17), (32, 12), (27, 20), (31, 32), (41, 36), (51, 32), (55, 20), (50, 12)]), b, False),
            (curva([(36, 26), (46, 26), (41, 34)]), ORO, True),
        ])
        for x in (35, 47):
            c.d.ellipse(c.e(x - 2, 18, x + 2, 23.4), fill=TINTA)
        if op.get("sudor"):
            for x, y in ((20, 10), (63, 8), (67, 22)):
                c.unir([(curva([(x, y - 4), (x + 2.4, y + 1), (x, y + 3.4), (x - 2.4, y + 1)]), (150, 190, 205), False)])
            c.unir([(curva([(80, 44), (74, 22), (88, 12), (104, 20), (104, 34)]), CINA, False)])  # abanico
            for x, y in ((80, 19), (89, 15), (99, 20)):
                c.lin([(83, 42), (x, y)], PERG, 0.6)
    return (lambda h: L(110, h)), f


def _huevo(op):
    def f(c):
        c.unir([(curva([(40, 4), (20, 20), (8, 52), (14, 80), (40, 95), (66, 80), (72, 52), (60, 20)]), BLANCO, False),
                (curva([(9, 58), (24, 52), (40, 60), (56, 52), (71, 58), (66, 80), (40, 94), (14, 80)]), (120, 158, 178), True)])
        for x, y in ((24, 70), (48, 74), (36, 84)):
            c.lin(curva([(x, y), (x + 5, y - 3), (x + 10, y), (x + 5, y - 3)])[:15], BLANCO, 0.9)
    return (lambda h: L(80, h)), f


def _monstruo(op):
    def f(c):
        p, q = (150, 120, 92), (124, 98, 76)
        c.unir([
            (miembro((36, 78), (33, 88), (30, 95), 8, 6, 5), q, False), (miembro((74, 78), (77, 88), (80, 95), 8, 6, 5), q, False),
            (miembro((22, 40), (10, 50), (11, 66), 7, 5, 4), p, False), (miembro((90, 40), (106, 34), (106, 16), 7, 5, 4), p, False),
            *[(curva([(x - q_, y), (x, y - q_), (x + q_, y), (x, y + q_)]), k, False) for x, y, q_, k in ((11, 65, 5, p), (105, 17, 5, p), (30, 93, 5, q), (80, 93, 5, q))],
            (curva([(30, 14), (22, 4), (18, 14), (24, 24)]), q, False), (curva([(80, 14), (88, 4), (92, 14), (86, 24)]), q, False),
            (curva([(55, 8), (28, 12), (16, 34), (16, 62), (28, 82), (55, 87), (82, 82), (94, 62), (94, 34), (82, 12)]), p, True),
            (curva([(55, 52), (34, 56), (30, 70), (55, 80), (80, 70), (76, 56)]), (190, 164, 132), False),
        ])
        for x in (28, 82):  # un palmo entre los ojos
            c.d.ellipse(c.e(x - 7, 26, x + 7, 41), fill=BLANCO, outline=TINTA, width=c.g); c.d.ellipse(c.e(x - 3, 31, x + 3, 38), fill=TINTA)
        c.lin(curva([(38, 58), (55, 68), (72, 58), (55, 68)])[:15], TINTA, 1.6)
    return (lambda h: L(116, h)), f


def _ovni(op):
    def f(c):
        c.d.polygon([(x * c.u, y * c.u) for x, y in ((56, 60), (104, 60), (134, 100), (26, 100))], fill=(240, 226, 150, 120))
        c.unir([(curva([(50, 40), (54, 18), (80, 8), (106, 18), (110, 40)]), (160, 196, 204), False),
                (curva([(6, 50), (40, 36), (80, 32), (120, 36), (154, 50), (120, 62), (80, 66), (40, 62)]), (150, 146, 156), True)])
        for x in (36, 62, 98, 124):
            c.d.ellipse(c.e(x - 4, 46, x + 4, 54), fill=CINA, outline=TINTA, width=c.g // 2)
    return (lambda h: L(160, h)), f


def _radio(op):
    def f(c):
        c.unir([(curva([(8, 93), (8, 44), (24, 14), (60, 6), (96, 14), (112, 44), (112, 93), (60, 94)]), MADERA, False)])
        c.unir([(curva([(28, 60), (34, 32), (60, 22), (86, 32), (92, 60), (60, 64)]), PERG, False)])
        for x in (44, 54, 66, 76):
            c.lin([(x, 30), (x, 60)], (150, 130, 100), 1.2)
        for x in (36, 84):
            c.elip(x - 7, 74, x + 7, 88, ORO)
        c.txt(60, 81, op.get("texto", "1956"), 11, PERG)
    return (lambda h: L(120, h)), f


def _olla(op):
    def f(c):
        c.lin([(60, 92), (46, 96)], TINTA, 2); c.lin([(100, 92), (114, 96)], TINTA, 2)
        for k, t in enumerate(op.get("mapas", ["", "", ""])):
            x = 42 + k * 38
            c.rect(x - 16, 6 + (k % 2) * 8, x + 16, 50, PERG, 1); c.txt(x, 24 + (k % 2) * 6, t, 6.4, CINA)
        c.unir([(miembro((16, 52), (4, 58), (14, 68), 2.4, 2.4, 2.4), (70, 68, 80), False), (miembro((144, 52), (156, 58), (146, 68), 2.4, 2.4, 2.4), (70, 68, 80), False),
                (curva([(12, 42), (80, 47), (148, 42), (146, 70), (124, 92), (80, 96), (36, 92), (14, 70)]), (84, 82, 96), False)])
        c.lin(curva([(14, 48), (80, 54), (146, 48), (80, 54)])[:15], TINTA, 1.2)
    return (lambda h: L(160, h)), f


def _hielo(op):
    """Corte esquemático: roca hundida bajo el hielo (`sin`: sin hielo, la roca sube)."""
    sin = op.get("sin")
    def f(c):
        c.d.rectangle(c.e(2, 56, 178, 98), fill=(120, 158, 178))
        s = -14 if sin else 0
        roca = [(20, 98), (34, 66), (52, 62 + s * 0.4), (76, 72 + s), (102, 74 + s), (128, 68 + s * 0.8), (146, 64), (160, 98)]
        fs = [] if sin else [(curva([(30, 62), (44, 34), (78, 16), (112, 18), (140, 38), (152, 62), (128, 72), (76, 76)]), (232, 240, 242), False)]
        c.unir(fs + [(roca, (140, 118, 94), True)])
        c.lin([(2, 56), (30, 56)], TINTA, 0.8); c.lin([(152, 56), (178, 56)], TINTA, 0.8)
        if not sin:
            c.txt(92, 44, "hielo", 11)
        c.txt(92, 88, "roca", 11, PERG)
    return (lambda h: L(180, h)), f


def _tierras():
    return json.loads((RAIZ / "canales/palimpsesto/datos/mundo.json").read_text(encoding="utf-8"))["poligonos"]


def _antartida(op):
    """Costa actual (Natural Earth), proyección polar."""
    def f(c):
        for t in _tierras():
            if t["hueco"] or min(y for _, y in t["p"]) > -62 or max(y for _, y in t["p"]) > -58:
                continue
            pts = []
            for lo, la in t["p"]:
                if la < -89 or abs(lo) > 179.95 and la < -84.9:
                    continue
                q = math.tan(math.radians((90 + la) / 2)) * 222
                pts.append((50 + q * math.sin(math.radians(lo)), 50 - q * math.cos(math.radians(lo))))
            if len(pts) > 3:
                c.unir([(pts, (232, 240, 242), False)])
        if op.get("texto"):
            c.txt(52, 50, op["texto"], op.get("tam", 9), CINA)
    return (lambda h: L(100, h)), f


def _espanola(op):
    """La Española real (Natural Earth); `gira` = grados."""
    def f(c):
        t = next(t for t in _tierras() if not t["hueco"] and any(-71 < x < -70 and 18 < y < 20 for x, y in t["p"]) and all(-75 < x < -68 for x, _ in t["p"]))
        a, pts = math.radians(op.get("gira", 0)), []
        for x, y in t["p"]:
            x, y = (x + 71.3) * 0.945 * 16, -(y - 18.9) * 16
            pts.append((50 + x * math.cos(a) - y * math.sin(a), 50 + x * math.sin(a) + y * math.cos(a)))
        c.unir([(pts, (214, 128, 92) if op.get("rojo") else PERG, False)])
    return (lambda h: L(100, h)), f


OBJ = {"barco": _barco, "pez": _pez, "loro": _loro, "tocado": _tocado, "piedra": _piedra, "serpiente": _serpiente, "sol": _sol, "pinguino": _pinguino,
       "huevo": _huevo, "monstruo": _monstruo, "ovni": _ovni, "radio": _radio, "olla": _olla, "hielo": _hielo, "antartida": _antartida, "espanola": _espanola,
       "mesa": _mesa, "pergamino": _pergamino, "moneda": _moneda, "balanza": _balanza, "imprenta": _imprenta, "cabra": _cabra,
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


def mapa(ancho, alto, bbox, datos="mediterraneo"):
    """Costa real (Natural Earth, dominio público) en trazo de tinta. Devuelve (sprite, proyectar(lon, lat))."""
    lon0, lat0, lon1, lat1 = bbox
    k = 2
    cos = math.cos(math.radians((lat0 + lat1) / 2))
    esc = min(ancho / ((lon1 - lon0) * cos), alto / (lat1 - lat0))
    w, h = int((lon1 - lon0) * cos * esc), int((lat1 - lat0) * esc)
    pr = lambda lo, la: ((lo - lon0) * cos * esc, (lat1 - la) * esc)
    im = Image.new("RGBA", (w * k, h * k), (203, 211, 206, 255))
    d = ImageDraw.Draw(im)
    for p in json.loads((RAIZ / f"canales/palimpsesto/datos/{datos}.json").read_text(encoding="utf-8"))["poligonos"]:
        pts = [(x * k, y * k) for x, y in (pr(*q) for q in p["p"])]
        d.polygon(pts, fill=(203, 211, 206) if p["hueco"] else PERG, outline=TINTA, width=5)
    d.rectangle((0, 0, w * k - 1, h * k - 1), outline=TINTA, width=8)
    return im.resize((w, h), Image.LANCZOS), pr
