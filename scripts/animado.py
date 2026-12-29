"""Motor del formato "Palimpsesto animado" (DIR-GENERAL-PAL-02): papel, documentos pegados, el Cronista,
escenas por código, carteles y subtítulos dinámicos. PIL + FFmpeg, sin servicios de pago.

Uso:
    python3 scripts/animado.py video  producciones/<ID>/09-edicion/montaje.json [--solo 05,06]
    python3 scripts/animado.py shorts producciones/<ID>/09-edicion/shorts.json  [--solo S1]
    python3 scripts/animado.py storyboard producciones/<ID>/09-edicion/montaje.json   # tabla en 07-storyboard/
    python3 scripts/animado.py miniaturas producciones/<ID>/09-edicion/miniaturas.json
    python3 scripts/animado.py fotogramas <montaje.json> <carpeta> [--solo 05]        # un JPG por plano
  --ensayo   sin voz ni imágenes descargadas: tiempos estimados, audio mudo y tarjetas "FALTA IMAGEN".
             Escribe en render/ensayo/; nunca sirve como máster.

Plan: {"entrada", "cola", "capitulos", "silencios": {"<párrafo>": segundos}, "planos": [...]}. Cada plano:
  id, par (párrafo del guion) y, si no es el primero del párrafo, `desde`: palabras del texto en las que entra
  ("fin" = al acabar de hablar). Opcionales: fondo ("papel"|"negro"), cartel, grado (H|I|Hp|L o lista [[grado, en]]),
  rotulo, fuente (crédito), animacion (false = sin rótulo ANIMACIÓN), capas.
Capas (t = tipo; x, y = centro en fracciones del cuadro; en/sale = segundos o "@palabras del texto"; entra =
  pop|izq|der|abajo|arriba|fundido|nada):
  fig    quien, h, pose, gesto (habla|asiente|niega|salta|senala|quieto), nombre        (y = pies)
  img    img, w, h, recorte, gira, rot, marcas [[x0,y0,x1,y1]…], en_marcas, espejo              (documento pegado)
  txt    texto, tam, ancho, color, sans, resalta [palabras]
  cita   texto, pie, w, tam, resalta [palabras]                                           (cartela de pergamino)
  ficha  titulo, texto, w, h                                                              (tarjeta de archivo)
  obj    o (scripts/objetos.py), h, op, gesto (oscila|quieto)
  linea  eventos [[año, texto, en]], w        mapa  bbox, datos, w, h, puntos [[nombre, lon, lat, en]], flechas [[lon,lat,lon,lat,en]]
  hilo   de [x,y], a [x,y]     sello  texto, rot     palimpsesto  arriba, abajo, w (firma visual del canal)
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
import wave
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import montaje  # noqa: E402  (subtítulos SRT y marcas de tiempo)
import narrar  # noqa: E402  (texto locutado del guion)
from objetos import mapa, objeto, serif  # noqa: E402
from personaje import figura  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
FPS = 25
PAPEL, TINTA, PERG, CINA, NEGRO, GRIS = "#EFE7D6", "#2B2A33", "#ECE1C8", "#9E2B25", "#0B0B0D", "#6E6758"
INTER = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
SIMB = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
GRADOS = {"H": ("●", "Hecho documentado"), "I": ("◐", "Interpretación académica"), "Hp": ("○", "Hipótesis"), "L": ("✕", "Leyenda")}
W, H = 1920, 1080
ENSAYO = False
CEREBRO = {}  # contexto compartido con los procesos hijos


@lru_cache(None)
def sans(tam, peso="SemiBold"):
    return ImageFont.truetype(INTER % peso, int(tam))


def vertical():
    return H > W


# ---------------------------------------------------------------- tiempos por palabra
def norma(t):
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9ñ]+", "", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def palabras(par):
    """[(palabra, ini, fin)] de un párrafo. Usa los tiempos por frase de narrar.py y reparte dentro según longitud."""
    out = []
    for f in par.get("frases") or [par]:
        ws = f["texto"].split()
        peso = [len(w) + 1.5 + (4 if w[-1] in ".?!…:" or w.endswith(('."', '?"', '!"')) else 2 if w[-1] in ",;" else 0) for w in ws]
        t, k = f["ini"], (f["fin"] - f["ini"]) / sum(peso)
        for w, p in zip(ws, peso):
            out.append((w, t, t + p * k))
            t += p * k
    return out


def buscar(par, frase):
    """Instante absoluto en que empieza `frase` dentro del párrafo (sin distinguir tildes ni signos)."""
    ps = [(n, a) for w, a, _ in palabras(par) for n in [norma(w)] if n]
    q = [n for n in map(norma, frase.split()) if n]
    for i in range(len(ps) - len(q) + 1):
        if [n for n, _ in ps[i:i + len(q)]] == q:
            return ps[i][1]
    raise SystemExit(f"«{frase}» no está en el párrafo: {par['texto'][:80]}…")


def estimar(guion):
    """Tiempos aproximados (150 palabras/min) para ensayar sin la voz."""
    t, out = 0.0, []
    for i, (_, pars) in enumerate(narrar.secciones(guion), 1):
        for p in pars:
            d = len(p.split()) / 2.5
            out.append({"seccion": i, "texto": p, "ini": round(t, 3), "fin": round(t + d, 3)})
            t += d + narrar.PAUSA_PARRAFO
        t += narrar.PAUSA_SECCION
    return out


def con_silencios(tiempos, silencios):
    """Desplaza los párrafos para dejar pausas extra (p. ej. el título). Devuelve (tiempos, [(instante, s)])."""
    out, acc, cortes = [], 0.0, []
    for k, p in enumerate(tiempos):
        q = dict(p, ini=p["ini"] + acc, fin=p["fin"] + acc)
        if p.get("frases"):
            q["frases"] = [dict(f, ini=f["ini"] + acc, fin=f["fin"] + acc) for f in p["frases"]]
        out.append(q)
        s = float(silencios.get(str(k), 0))
        if s:
            cortes.append((p["fin"] + 0.15, s))
            acc += s
    return out, cortes


def calendario(plan, tiempos, total):
    """[(ini, fin)] en fotogramas de cada plano, en orden."""
    ent, ini = plan["entrada"], []
    for k, p in enumerate(plan["planos"]):
        par = tiempos[p["par"]]
        if k == 0:
            t = 0.0
        elif p.get("desde") == "fin":
            t = par["fin"] + ent + 0.15
        elif p.get("desde"):
            t = buscar(par, p["desde"]) + ent - 0.12
        else:
            t = par["ini"] + ent - 0.2
        ini.append(round(t * FPS))
    faltan = set(range(len(tiempos))) - {p["par"] for p in plan["planos"]}
    if faltan:
        raise SystemExit(f"Párrafos sin plano: {sorted(faltan)}")
    fin = ini[1:] + [round((total + ent + plan["cola"]) * FPS)]
    for p, a, b in zip(plan["planos"], ini, fin):
        if b - a < FPS * 0.8:
            raise SystemExit(f"Plano {p['id']}: dura {(b - a) / FPS:.2f} s; los planos van en orden y duran ≥ 0,8 s.")
    return list(zip(ini, fin))


# ---------------------------------------------------------------- piezas (sprites con entrada y salida)
def suave(v):
    v = min(1.0, max(0.0, v))
    return 1 - (1 - v) ** 3


class Pieza:
    """Sprite centrado en (x, y) px. `dyn(t)` puede devolver otro sprite; `zoom` = acercamiento lento continuo."""
    def __init__(self, spr, x, y, en=0.0, sale=None, entra="pop", dyn=None, zoom=0.0, dur=1.0):
        self.spr, self.x, self.y, self.en, self.sale, self.entra, self.dyn, self.zoom, self.dur = spr, x, y, en, sale, entra, dyn, zoom, dur

    def pintar(self, im, t):
        if t < self.en or (self.sale is not None and t > self.sale + 0.25):
            return
        dx = dy = 0
        spr = self.spr
        if self.dyn:
            spr, dx, dy = self.dyn(t)
        v = suave((t - self.en) / 0.38) if self.entra != "nada" else 1
        alfa, k = v, 1.0
        if self.entra == "pop":
            k = 0.86 + 0.14 * v
        elif self.entra in ("izq", "der"):
            dx += (1 - v) * W * 0.16 * (-1 if self.entra == "izq" else 1)
        elif self.entra in ("abajo", "arriba"):
            dy += (1 - v) * H * 0.12 * (1 if self.entra == "abajo" else -1)
        if self.sale is not None and t > self.sale:
            alfa *= 1 - suave((t - self.sale) / 0.25)
        x, y = self.x + dx, self.y + dy
        if self.zoom and (v >= 1 or self.entra == "fundido"):  # subpíxel: transformación afín, sin saltos
            z = 1 + self.zoom * min(1, t / self.dur)
            w, h = spr.size
            spr = spr.transform((w, h), Image.AFFINE, (1 / z, 0, w / 2 * (1 - 1 / z), 0, 1 / z, h / 2 * (1 - 1 / z)), Image.BILINEAR)
        elif k < 0.999:
            spr = spr.resize((max(1, int(spr.width * k)), max(1, int(spr.height * k))), Image.BILINEAR)
        masc = spr.getchannel("A")
        if alfa < 0.999:
            masc = masc.point(lambda q: int(q * alfa))
        im.paste(spr, (round(x - spr.width / 2), round(y - spr.height / 2)), masc)


def caja_texto(texto, f, ancho, color, resalta=(), inter=1.12, centro=True, halo=None):
    """Texto en varias líneas (respeta \\n) con palabras resaltadas en cinabrio."""
    d = ImageDraw.Draw(Image.new("L", (8, 8)))
    res = {norma(w) for r in resalta for w in r.split()}
    lineas = []
    for bloque in texto.split("\n"):
        act = []
        for w in bloque.split():
            if act and d.textlength(" ".join(act + [w]), font=f) > ancho:
                lineas.append(act)
                act = []
            act.append(w)
        lineas.append(act)
    alto = int((sum(f.getmetrics())) * inter * 0.88)
    anchos = [d.textlength(" ".join(l), font=f) for l in lineas]
    im = Image.new("RGBA", (int(max(anchos)) + 24, alto * len(lineas) + 24), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    for k, (l, an) in enumerate(zip(lineas, anchos)):
        x, y = 12 + ((im.width - 24 - an) / 2 if centro else 0), 12 + alto * (k + 0.5)
        for w in l:
            dd.text((x, y), w, font=f, fill=CINA if norma(w) in res else color, anchor="lm",
                    stroke_width=7 if halo else 0, stroke_fill=halo)
            x += d.textlength(w + " ", font=f)
    return im


def con_sombra(im, radio=16, dy=10, fuerza=90):
    m = radio * 3
    out = Image.new("RGBA", (im.width + 2 * m, im.height + 2 * m), (0, 0, 0, 0))
    s = Image.new("L", (out.width // 4, out.height // 4), 0)
    a = im.getchannel("A").resize((max(1, im.width // 4), max(1, im.height // 4))).point(lambda v: v * fuerza // 255)
    s.paste(a, (m // 4, (m + dy) // 4))
    s = s.filter(ImageFilter.GaussianBlur(radio / 4)).resize(out.size, Image.BILINEAR)
    out.putalpha(s)
    out.alpha_composite(im, (m, m))
    return out


@lru_cache(None)
def fondo(clase, w, h):
    rng = np.random.default_rng(7)
    base = np.array([239, 231, 214] if clase == "papel" else [11, 11, 13], dtype=np.int16)
    fino = rng.integers(-3, 4, (h, w, 1), dtype=np.int16) if clase == "papel" else np.zeros((h, w, 1), np.int16)
    g = Image.fromarray(rng.integers(0, 256, (h // 60, w // 60), dtype=np.uint8)).resize((w, h), Image.BICUBIC)
    nube = (np.asarray(g, dtype=np.int16)[..., None] - 128) // (60 if clase == "papel" else 60)
    return Image.fromarray(np.clip(base + fino + nube, 0, 255).astype(np.uint8))


def abrir_imagen(c, pdir):
    ruta = pdir / c["img"]
    if not ruta.exists():
        if not ENSAYO:
            raise SystemExit(f"Falta {c['img']}: python3 scripts/descargar_recursos.py {pdir.name}")
        im = Image.new("RGB", (1200, int(1200 * c.get("prop", 0.7))), "#CFC6B2")
        ImageDraw.Draw(im).multiline_text((600, im.height / 2), "FALTA IMAGEN\n" + ruta.name[:38], font=sans(44), fill=TINTA, anchor="mm", align="center")
        return im
    im = Image.open(ruta)
    im.draft("RGB", (2600, 2600))
    im = ImageOps.exif_transpose(im).convert("RGB")
    if c.get("recorte"):
        x0, y0, x1, y1 = c["recorte"]
        im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    if c.get("gira"):  # notas y dibujos escritos en otra dirección: 90, 180 o 270 grados
        im = im.rotate(c["gira"], expand=True)
    return ImageOps.mirror(im) if c.get("espejo") else im


def pegar_documento(c, pdir):
    """Imagen "pegada" con cinta. Devuelve (sprite, sprite con las marcas o None)."""
    im = abrir_imagen(c, pdir)
    k = min(c.get("w", 0.5) * W / im.width, c.get("h", 0.66) * H / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)

    def tarjeta(marcas):
        b = Image.new("RGBA", (im.width + 24, im.height + 24), (250, 246, 236, 255))
        b.paste(im, (12, 12))
        if marcas:
            capa = Image.new("RGBA", b.size, (0, 0, 0, 0))
            dc = ImageDraw.Draw(capa)
            for x0, y0, x1, y1 in marcas:
                dc.rectangle((12 + x0 * im.width, 12 + y0 * im.height, 12 + x1 * im.width, 12 + y1 * im.height),
                             fill=(158, 43, 37, 50), outline=(158, 43, 37, 255), width=5)
            b.alpha_composite(capa)
        m = Image.new("RGBA", (b.width + 40, b.height + 60), (0, 0, 0, 0))
        m.alpha_composite(b, (20, 36))
        for cx, ang in ((0.2, 5), (0.8, -5)):
            cinta = Image.new("RGBA", (120, 38), (226, 211, 150, 215)).rotate(ang, expand=True, resample=Image.BICUBIC)
            m.alpha_composite(cinta, (int(20 + cx * b.width - cinta.width / 2), 14))
        return con_sombra(m.rotate(c.get("rot", 0), expand=True, resample=Image.BICUBIC))
    return tarjeta(None), tarjeta(c["marcas"]) if c.get("marcas") else None


def hacer_figura(c, en, sale, ctx):
    alto = c.get("h", 0.48) * min(W, H)
    pose = dict(c.get("pose") or {}, quien=c.get("quien", "cronista"))
    gesto = c.get("gesto", "habla" if pose["quien"] == "cronista" else "quieto")
    fase = (sum(map(ord, c.get("quien", "c"))) % 10) * 0.37
    ref = figura(alto, pose)
    base_b = pose.get("brazo", -20)

    def dyn(t):
        q, dx, dy = dict(pose), 0.0, 0.0
        if (t + fase) % 3.4 < 0.12:
            q["ojos"] = "cerrados"
        if gesto == "habla" and ctx["voz"](t) and int(t * 8) % 2 == 0:
            q["boca"] = "abierta"
        if gesto in ("habla", "senala"):
            q["brazo"] = base_b + 7 * math.sin(2.1 * t + fase)
        elif gesto == "niega":
            q["mira"] = round(math.sin(5 * t), 1)
        elif gesto == "salta":
            dy = -abs(math.sin(4.2 * t)) * alto * 0.05
        elif gesto == "asiente":
            dy = abs(math.sin(3 * t)) * alto * 0.012
        dy += math.sin(1.7 * t + fase) * alto * 0.004  # respiración
        return figura(alto, q), dx, dy
    x, pies = c["x"] * W, c.get("y", 0.785 if c.get("nombre") else 0.80) * H
    ps = [Pieza(ref, x, pies - ref.height / 2, en, sale, c.get("entra", "abajo"), dyn)]
    if c.get("nombre"):
        e = caja_texto(c["nombre"], serif(40 if not vertical() else 46, 700), W, TINTA)
        ps.append(Pieza(e, x, pies + e.height * 0.42, en + 0.2, sale, "fundido"))
    return ps


def hacer_cita(c):
    f = serif(c.get("tam", 54), 600)
    ancho = c.get("w", 0.5) * W
    t = caja_texto(c["texto"], f, ancho - 110, TINTA, c.get("resalta", ()))
    pie = caja_texto(c["pie"], sans(26, "Regular"), ancho - 110, GRIS) if c.get("pie") else None
    im = Image.new("RGBA", (int(ancho), t.height + 76 + (pie.height + 4 if pie else 0)), PERG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=TINTA, width=5)
    d.rectangle((0, 0, 16, im.height), fill=CINA)
    im.alpha_composite(t, ((im.width - t.width) // 2, 38))
    if pie:
        im.alpha_composite(pie, ((im.width - pie.width) // 2, 40 + t.height))
    return con_sombra(im.rotate(c.get("rot", 0), expand=True, resample=Image.BICUBIC))


def hacer_ficha(c):
    ancho = int(c.get("w", 0.3) * W)
    tit = caja_texto(c["titulo"], serif(c.get("tam", 60), 700), ancho - 50, CINA)
    txt = caja_texto(c["texto"], sans(c.get("tam_texto", 36), "Medium"), ancho - 60, TINTA, c.get("resalta", ()), 1.25) if c.get("texto") else None
    alto = max(int(c.get("h", 0) * H), tit.height + (txt.height + 24 if txt else 0) + 60)
    im = Image.new("RGBA", (ancho, alto), (250, 246, 236, 255))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, ancho - 1, alto - 1), outline=TINTA, width=5)
    im.alpha_composite(tit, ((ancho - tit.width) // 2, 26))
    if txt:
        d.line((40, 34 + tit.height, ancho - 40, 34 + tit.height), fill=TINTA, width=3)
        im.alpha_composite(txt, ((ancho - txt.width) // 2, 44 + tit.height))
    return con_sombra(im.rotate(c.get("rot", 0), expand=True, resample=Image.BICUBIC))


def hacer_cartel(texto):
    t = caja_texto(texto, serif(58, 700), W * 0.8, TINTA)
    im = Image.new("RGBA", (t.width + 70, t.height + 14), PERG)
    im.alpha_composite(t, (35, 5))
    ImageDraw.Draw(im).rectangle((0, 0, im.width - 1, im.height - 1), outline=TINTA, width=4)
    ImageDraw.Draw(im).rectangle((8, 8, im.width - 9, im.height - 9), outline=CINA, width=2)
    return con_sombra(im, 10, 6)


def hacer_sello(c):
    t = caja_texto(c["texto"], sans(c.get("tam", 56), "Black"), W * 0.8, CINA)
    im = Image.new("RGBA", (t.width + 40, t.height + 16), (239, 231, 214, 225))
    im.alpha_composite(t, (20, 8))
    ImageDraw.Draw(im).rounded_rectangle((3, 3, im.width - 4, im.height - 4), 10, outline=CINA, width=7)
    return im.rotate(c.get("rot", 7), expand=True, resample=Image.BICUBIC)


def hacer_grado(g):
    s, n = GRADOS[g]
    f, fs = sans(28), ImageFont.truetype(SIMB, 32)
    an = ImageDraw.Draw(Image.new("L", (4, 4))).textlength(n, font=f)
    im = Image.new("RGBA", (int(an) + 82, 52), (250, 246, 236, 235))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 51), 8, outline=CINA, width=3)
    d.text((32, 26), s, font=fs, fill=CINA, anchor="mm")
    d.text((56, 26), n, font=f, fill=TINTA, anchor="lm")
    return im


def construir(p, ctx, pdir):
    """Convierte un plano del plan en piezas listas para pintar."""
    dur, en = ctx["dur"], ctx["en"]
    ps, oscuro = [], p.get("fondo") == "negro"
    animado = False
    for n, c in enumerate(p.get("capas", [])):
        a, sale, t = en(c.get("en", 0.12 * min(n, 6))), en(c["sale"]) if "sale" in c else None, c["t"]
        x, y, entra = c.get("x", 0.5) * W, c.get("y", 0.45) * H, c.get("entra", "pop")
        if t == "fig":
            ps += hacer_figura(c, a, sale, ctx)
            animado = True
        elif t == "img":
            limpio, marcado = pegar_documento(c, pdir)
            ps.append(Pieza(limpio, x, y, a, sale, entra, zoom=c.get("zoom", 0.05), dur=dur))
            if marcado:
                ps.append(Pieza(marcado, x, y, max(a + 0.5, en(c.get("en_marcas", 1.0))), sale, "fundido", zoom=c.get("zoom", 0.05), dur=dur))
        elif t == "txt":
            f = sans(c.get("tam", 60), "Bold") if c.get("sans") else serif(c.get("tam", 80), 700)
            col = c.get("color", PERG if oscuro else TINTA)
            ps.append(Pieza(caja_texto(c["texto"], f, c.get("ancho", 0.8) * W, col, c.get("resalta", ())), x, y, a, sale, entra))
        elif t in ("cita", "ficha", "sello"):
            ps.append(Pieza({"cita": hacer_cita, "ficha": hacer_ficha, "sello": hacer_sello}[t](c), x, y, a, sale, entra))
        elif t == "obj":
            animado = True
            alto, op = c.get("h", 0.4) * min(W, H), c.get("op", {})
            if c.get("gesto") == "oscila":  # la balanza se inclina y vuelve
                dyn = lambda s, alto=alto, op=op, o=c["o"]: (objeto(o, alto, **dict(op, ang=round(9 * math.sin(1.5 * s) * 2) / 2)), 0, 0)
                ps.append(Pieza(dyn(0)[0], x, y, a, sale, entra, dyn))
            else:
                s = objeto(c["o"], alto, **op)
                ps.append(Pieza(s.rotate(c["rot"], expand=True, resample=Image.BICUBIC) if c.get("rot") else s, x, y, a, sale, entra))
        elif t == "linea":
            w, n_e = c.get("w", 0.86) * W, len(c["eventos"])
            eje = Image.new("RGBA", (int(w), 14), (0, 0, 0, 0))
            ImageDraw.Draw(eje).line((0, 7, w, 7), fill=PERG if oscuro else TINTA, width=6)
            ps.append(Pieza(eje, x, y, a, sale, "fundido"))
            for k, (anio, txt, cu) in enumerate(c["eventos"]):
                ex, arriba, t0 = x - w / 2 + w * (k + 0.5) / n_e, k % 2 == 0, en(cu)
                punto = Image.new("RGBA", (30, 30), (0, 0, 0, 0))
                ImageDraw.Draw(punto).ellipse((2, 2, 28, 28), fill=CINA, outline=TINTA, width=4)
                ps.append(Pieza(punto, ex, y, t0, sale, "pop"))
                e = caja_texto(anio, serif(58, 700), 500, CINA)
                q = caja_texto(txt, sans(28, "Medium"), w / n_e * 1.55, TINTA, inter=1.2)
                s = 1 if not arriba else -1
                if arriba:
                    ps += [Pieza(q, ex, y - 40 - q.height / 2, t0, sale, "fundido"), Pieza(e, ex, y - 40 - q.height - e.height * 0.4, t0, sale, "fundido")]
                else:
                    ps += [Pieza(e, ex, y + 30 + e.height / 2, t0, sale, "fundido"), Pieza(q, ex, y + 24 + e.height * s + q.height / 2, t0, sale, "fundido")]
        elif t == "mapa":
            animado = True
            m, pr = mapa(c.get("w", 0.6) * W, c.get("h", 0.66) * H, c["bbox"], c.get("datos", "mediterraneo"))
            ps.append(Pieza(con_sombra(m), x, y, a, sale, entra))
            aqui = lambda lo, la: (x - m.width / 2 + pr(lo, la)[0], y - m.height / 2 + pr(lo, la)[1])
            for lo0, la0, lo1, la1, cu in c.get("flechas", []):
                ps.append(Trazo(aqui(lo0, la0), aqui(lo1, la1), en(cu), sale, True))
            for nom, lo, la, cu in c.get("puntos", []):
                px, py = aqui(lo, la)
                s = Image.new("RGBA", (26, 26), (0, 0, 0, 0))
                ImageDraw.Draw(s).ellipse((2, 2, 24, 24), fill=CINA, outline=TINTA, width=4)
                e = caja_texto(nom, serif(44, 700), 500, TINTA, halo=PERG)
                ps += [Pieza(s, px, py, en(cu), sale, "pop"), Pieza(e, px, py - 32, en(cu), sale, "fundido")]
        elif t == "hilo":
            ps.append(Trazo((c["de"][0] * W, c["de"][1] * H), (c["a"][0] * W, c["a"][1] * H), a, sale, False))
        elif t == "palimpsesto":
            f1, f2, an = serif(c.get("tam", 96), 700), serif(c.get("tam", 96), 700), c.get("ancho", 0.8) * W
            arriba, abajo = caja_texto(c["arriba"], f1, an, PERG if oscuro else TINTA), caja_texto(c["abajo"], f2, an, "#D8604F" if oscuro else CINA)
            corte = en(c.get("en_abajo", dur * 0.45))
            ps += [Pieza(arriba, x, y, a, corte, "fundido"), Revelado(abajo, x, y, corte, 1.4)]
        else:
            raise SystemExit(f"Plano {p['id']}: capa desconocida «{t}»")
    # rótulos fijos
    m, arriba, libre = 40, 46, W
    if p.get("cartel"):
        s = hacer_cartel(p["cartel"])
        libre = (W - s.width) / 2 - m - 10
        ps.append(Pieza(s, W / 2, (84 if not vertical() else H * 0.215), 0.1, None, "arriba"))
    izq = [(p["fuente"], "Regular", GRIS)] if p.get("fuente") else []
    izq += [(p["rotulo"], "SemiBold", CINA)] if p.get("rotulo") else []
    yy = arriba if not vertical() else H * 0.805
    for txt, peso, col in izq:
        s = caja_texto(txt, sans(25 if not vertical() else 27, peso), W * 0.84 if vertical() else min(libre, W * 0.62),
                       "#B9AE98" if oscuro and col == GRIS else col, centro=False)
        ps.append(Pieza(s, m + s.width / 2, yy + s.height / 2 - 14, 0.2, None, "fundido"))
        yy += s.height - 12
    gs = p.get("grado")
    gs = [[gs, 0.3]] if isinstance(gs, str) else gs or []
    for k, (g, cu) in enumerate(gs):
        s = hacer_grado(g)
        fin = en(gs[k + 1][1]) if k + 1 < len(gs) else None
        gx = W - m - s.width / 2 if not vertical() else W / 2
        ps.append(Pieza(s, gx, 60 if not vertical() else H * 0.186, en(cu), fin, "fundido"))
    if p.get("animacion", animado):
        s = caja_texto("ANIMACIÓN", sans(22), W, "#B9AE98" if oscuro else GRIS)
        ps.append(Pieza(s, m + s.width / 2, H - 38 if not vertical() else H * 0.785, 0, None, "nada"))
    if p.get("aviso"):
        s = hacer_cita({"texto": p["aviso"], "tam": 36, "w": 0.42 if not vertical() else 0.8})
        ps.append(Pieza(s, W - m - s.width / 2 + 30, H * 0.235, 0.2, 4.2, "fundido"))
    return ps


class Trazo:
    """Hilo rojo de detective o flecha: se dibuja de un punto a otro."""
    def __init__(self, a, b, en, sale, flecha):
        self.a, self.b, self.en, self.sale, self.flecha = a, b, en, sale, flecha

    def pintar(self, im, t):
        if t < self.en or (self.sale is not None and t > self.sale):
            return
        v = suave((t - self.en) / 0.8)
        (x0, y0), (x1, y1) = self.a, self.b
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + (abs(x1 - x0) * 0.10 if not self.flecha else -abs(x1 - x0) * 0.22)
        pts = [((1 - s) ** 2 * x0 + 2 * s * (1 - s) * cx + s * s * x1, (1 - s) ** 2 * y0 + 2 * s * (1 - s) * cy + s * s * y1)
               for s in (v * i / 24 for i in range(25))]
        d = ImageDraw.Draw(im)
        d.line(pts, fill=CINA, width=8, joint="curve")
        if self.flecha:
            (xa, ya), (xb, yb) = pts[-3], pts[-1]
            an = math.atan2(yb - ya, xb - xa)
            d.polygon([(xb + 14 * math.cos(an), yb + 14 * math.sin(an))] + [(xb + 24 * math.cos(an + s), yb + 24 * math.sin(an + s)) for s in (2.5, -2.5)], fill=CINA)
        else:
            for x, y in (pts[0], pts[-1]):
                d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=CINA, outline=TINTA, width=4)


class Revelado:
    """Firma "palimpsesto": el texto inferior aparece de izquierda a derecha bajo el que se borra."""
    def __init__(self, spr, x, y, en, dur):
        self.spr, self.x, self.y, self.en, self.dur = spr, x, y, en, dur

    def pintar(self, im, t):
        if t < self.en:
            return
        w = self.spr.width
        v = min(1.0, (t - self.en) / self.dur) * (w + 200)
        ramp = np.clip((v - np.arange(w)) / 200, 0, 1)
        a = Image.fromarray((np.asarray(self.spr.getchannel("A")) * ramp).astype(np.uint8))
        im.paste(self.spr, (round(self.x - w / 2), round(self.y - self.spr.height / 2)), a)


# ---------------------------------------------------------------- subtítulos dinámicos
def grupos(par, claves):
    """Grupos de 2–3 palabras: [(ini, fin, [(palabra, es_clave)])]; no cruzan los signos de puntuación."""
    out, act = [], []
    romano = lambda w: re.fullmatch(r"[IVX]+[.,;:?!]*", w) is not None  # "León X" no se separa
    for w, a, b in palabras(par):
        if act and not romano(w) and (len(act) >= 3 or len(" ".join(x[0] for x in act)) + len(w) > 20):
            cola = []
            while len(act) > 1 and act[-1][0].lower() in montaje.DEBILES:  # no termina en artículo o preposición
                cola.insert(0, act.pop())
            out.append(act)
            act = cola
        act.append((w, a, b))
        if w[-1] in ".,;:?!…»" or w[-1] == '"' and len(w) > 1:
            out.append(act)
            act = []
    out += [act] if act else []
    junt = []
    for g in out:  # una palabra suelta y breve se une a la anterior si cabe
        if junt and len(g) == 1 and len(junt[-1]) < 3 and len(" ".join(x[0] for x in junt[-1] + g)) <= 20 and junt[-1][-1][0][-1] not in ".?!:":
            junt[-1] += g
        else:
            junt.append(list(g))
    return [(g[0][1], g[-1][2], [(w, norma(w) in claves) for w, _, _ in g]) for g in junt]


@lru_cache(maxsize=64)
def sprite_subtitulo(items):
    limpio = [(re.sub(r"[.,;:]+$", "", re.sub(r'[«»"“”()]', "", w)).upper(), c) for w, c in items]
    tam = 76 if not vertical() else 88
    while True:
        f = sans(tam, "Black")
        d = ImageDraw.Draw(Image.new("L", (4, 4)))
        esp = d.textlength(" ", font=f) + tam * 0.2
        an = [d.textlength(w, font=f) for w, _ in limpio]
        total = sum(an) + esp * (len(an) - 1)
        if total < W * (0.86 if vertical() else 0.7):
            break
        tam -= 6
    im = Image.new("RGBA", (int(total) + 40, tam + 50), (0, 0, 0, 0))
    d, x = ImageDraw.Draw(im), 20
    for (w, c), q in zip(limpio, an):
        d.text((x, im.height / 2), w, font=f, fill=CINA if c else "#FFFFFF", anchor="lm", stroke_width=9, stroke_fill="#FFFFFF" if c else TINTA)
        x += q + esp
    return im


# ---------------------------------------------------------------- render
def pintar_plano(k, solo_t=None):
    """Genera los fotogramas del plano k; con `solo_t` (fracción) devuelve una sola imagen."""
    C = CEREBRO
    p, (f0, f1), pdir = C["planos"][k], C["cal"][k], C["pdir"]
    ini, dur, par = f0 / FPS, (f1 - f0) / FPS, C["tiempos"][p["par"]]
    ent = C["entrada"]

    def en(v):
        if isinstance(v, str):
            return dur - 0.6 if v == "@fin" else max(0.0, buscar(par, v.lstrip("@")) + ent - ini - 0.1)
        return v
    env = C["voz"]
    ctx = {"dur": dur, "en": en, "voz": lambda t: env is None or (0 <= f0 + int(t * FPS) < len(env) and env[f0 + int(t * FPS)])}
    piezas = construir(p, ctx, pdir)
    base = fondo(p.get("fondo", "papel"), W, H)
    subs = [g for g in C["subs"] if g[1] > ini and g[0] < ini + dur]
    ys = H * 0.895 if not vertical() else H * 0.70

    def cuadro(n):
        t = n / FPS
        im = base.copy()
        for z in piezas:
            z.pintar(im, t)
        if not p.get("continua") and n >= f1 - f0 - 4 and k + 1 < len(C["planos"]):  # salida breve al papel
            im = Image.blend(im, fondo(C["planos"][k + 1].get("fondo", "papel"), W, H), (n - (f1 - f0) + 5) / 6)
        for a, b, items in subs:
            if a <= ini + t < b:
                s = sprite_subtitulo(tuple(items))
                v = suave((ini + t - a) / 0.1)
                if v < 1:
                    s = s.resize((int(s.width * (0.9 + 0.1 * v)), int(s.height * (0.9 + 0.1 * v))), Image.BILINEAR)
                im.paste(s, (int((W - s.width) / 2), int(ys - s.height / 2)), s)
        if C.get("marco"):
            im.paste(C["marco"], (0, 0), C["marco"])
        return im
    if solo_t is not None:
        return cuadro(int((f1 - f0 - 6) * solo_t))
    return map(cuadro, range(f1 - f0))


def render_plano(k):
    C = CEREBRO
    out = C["tmp"] / f"{C['planos'][k]['id']}.mp4"
    imgs = [C["pdir"] / c["img"] for c in C["planos"][k].get("capas", []) if c.get("img")]
    subs = [s for s in C["subs"] if s[1] * FPS > C["cal"][k][0] and s[0] * FPS < C["cal"][k][1]]
    huella = hashlib.sha1(json.dumps([C["planos"][k], C["planos"][k + 1].get("fondo") if k + 1 < len(C["planos"]) else None, C["cal"][k], subs, W,
                                      [i.stat().st_mtime for i in imgs if i.exists()], C["motor"], C["titulo"]], sort_keys=True).encode()).hexdigest()
    marca = out.with_suffix(".sha")
    if out.exists() and marca.exists() and marca.read_text() == huella:
        return out, False
    marca.unlink(missing_ok=True)
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "2", str(out)], stdin=subprocess.PIPE)
    for im in pintar_plano(k):
        pr.stdin.write(im.tobytes())
    pr.stdin.close()
    if pr.wait():
        raise SystemExit(f"ffmpeg falló en el plano {out.stem}")
    marca.write_text(huella)
    return out, True


def leer_wav(ruta):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(ruta), "-f", "s16le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.int16)


def preparar(plan, pdir, audio_dir, guion, tmp):
    """Llena CEREBRO con tiempos, calendario, subtítulos y envolvente de la voz. Devuelve (audio, tiempos)."""
    if ENSAYO:
        tiempos, crudo = estimar(guion), None
        total = tiempos[-1]["fin"] + narrar.PAUSA_PARRAFO
    else:
        tiempos = json.loads((audio_dir / "tiempos.json").read_text(encoding="utf-8"))
        textos = [p for _, ps in narrar.secciones(guion) for p in ps]
        if [t["texto"] for t in tiempos] != textos:
            raise SystemExit("La narración no corresponde al guion actual: vuelva a ejecutar scripts/narrar.py")
        crudo = leer_wav(audio_dir / "narracion.wav")
        total = len(crudo) / 48000
    tiempos, cortes = con_silencios(tiempos, plan.get("silencios", {}))
    total += sum(s for _, s in cortes)
    voz, audio = None, None
    if crudo is not None:
        trozos, i = [np.zeros(int(plan["entrada"] * 48000), np.int16)], 0
        for t, s in cortes:
            j = int(t * 48000)
            trozos += [crudo[i:j], np.zeros(int(s * 48000), np.int16)]
            i = j
        audio = np.concatenate(trozos + [crudo[i:], np.zeros(int(plan["cola"] * 48000), np.int16)])
        q = audio[:len(audio) // 1920 * 1920].reshape(-1, 1920).astype(np.float32)  # 1920 muestras = 1 fotograma
        voz = np.sqrt((q ** 2).mean(1)) > 700
    neg = narrar.negritas(guion)
    ent = plan["entrada"]
    subs = [(round(a + ent, 3), round(b + ent, 3), items) for k, p in enumerate(tiempos) for a, b, items in grupos(p, neg[k])]
    motor = "".join(hashlib.sha1((Path(__file__).parent / f).read_bytes()).hexdigest() for f in ("animado.py", "objetos.py", "personaje.py"))
    CEREBRO.clear()
    CEREBRO.update(planos=plan["planos"], cal=calendario(plan, tiempos, total), tiempos=tiempos, entrada=ent, pdir=pdir, subs=subs,
                   voz=voz, tmp=tmp, motor=motor, marco=None, titulo="")
    return audio, tiempos


def montar(audio, salida, solo=None):
    """Renderiza los planos (en paralelo, solo los que cambiaron), los une y añade la voz."""
    C = CEREBRO
    C["tmp"].mkdir(parents=True, exist_ok=True)
    ks = [k for k, p in enumerate(C["planos"]) if solo is None or p["id"] in solo]
    with Pool(os.cpu_count()) as pool:
        for k, (out, nuevo) in zip(ks, pool.imap(render_plano, ks, 1)):
            if nuevo:
                print(f"plano {out.stem}: {(C['cal'][k][1] - C['cal'][k][0]) / FPS:5.2f} s", flush=True)
    if solo is not None:
        return
    (C["tmp"] / "lista.txt").write_text("".join(f"file '{p['id']}.mp4'\n" for p in C["planos"]))
    n = C["cal"][-1][1]
    wav = C["tmp"] / "voz.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(48000)
        muestras = np.zeros(n * 1920, np.int16)
        if audio is not None:
            m = min(len(audio), len(muestras))
            muestras[:m] = audio[:m]
        w.writeframes(muestras.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(C["tmp"] / "lista.txt"), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(salida)], check=True)
    print("✔", salida, f"({n / FPS:.1f} s)")


def raiz_produccion(ruta):
    ruta = Path(ruta).resolve()
    return ruta.parent.parent if re.match(r"\d\d-", ruta.parent.name) else ruta.parent


def carpeta_render(pdir):
    r = pdir / "render" / "ensayo" if ENSAYO else pdir / "render"
    r.mkdir(parents=True, exist_ok=True)
    return r


def video(ruta, solo):
    plan, pdir = json.loads(Path(ruta).read_text(encoding="utf-8")), raiz_produccion(ruta)
    r = carpeta_render(pdir)
    audio, tiempos = preparar(plan, pdir, pdir / "recursos/audio", (pdir / "06-guion/guion.md").read_text(encoding="utf-8"), r / "planos")
    montar(audio, r / "master.mp4", solo)
    montaje.subtitulos(tiempos, plan["entrada"], r / "subtitulos.srt")
    caps, vistos = [], set()
    for t in tiempos:
        if t["seccion"] not in vistos:
            vistos.add(t["seccion"])
            caps.append(f"{montaje.hms(0 if not caps else t['ini'] + plan['entrada'], srt=False)} {plan['capitulos'][t['seccion'] - 1]}")
    (r / "capitulos.txt").write_text("\n".join(caps) + "\n", encoding="utf-8")


def marco_short(titulo):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, int(H * 0.158)), fill=TINTA)
    d.rectangle((0, int(H * 0.158), W, int(H * 0.158) + 8), fill=CINA)
    d.text((W / 2, H * 0.045), "PALIMPSESTO", font=sans(36), fill="#D8604F", anchor="mm")
    s = caja_texto(titulo, serif(78, 700), W * 0.9, PERG, inter=0.95)
    im.alpha_composite(s, ((W - s.width) // 2, int(H * 0.108 - s.height / 2)))
    return im


def miniaturas(ruta):
    """Miniaturas 1280×720 con las mismas capas que un plano: {"miniaturas": [{"id", "texto", "capas": […]}]}."""
    pdir = raiz_produccion(ruta)
    r = carpeta_render(pdir) / "miniaturas"
    r.mkdir(exist_ok=True)
    for m in json.loads(Path(ruta).read_text(encoding="utf-8"))["miniaturas"]:
        if len(m["texto"].split()) > 4:
            raise SystemExit(f"Miniatura {m['id']}: más de 4 palabras.")
        im = fondo(m.get("fondo", "papel"), W, H).copy()
        ctx = {"dur": 10, "en": lambda v: v if not isinstance(v, str) else 0, "voz": lambda t: False}
        for z in construir({"id": m["id"], "par": 0, "animacion": False, "fondo": m.get("fondo", "papel"), "capas": m["capas"]}, ctx, pdir):
            z.pintar(im, 9.0)
        im.resize((1280, 720), Image.LANCZOS).save(r / f"miniatura_{m['id']}.jpg", quality=92)
        print(f"✔ miniatura_{m['id']}.jpg · {m['texto']}")


def guion_short(s):
    return "# Short\n\n## 1. " + s["titulo"] + "\n\n" + "\n\n".join(s["parrafos"]) + "\n"


def shorts(ruta, solo, carpeta=None):
    global W, H
    W, H = 1080, 1920
    plan, pdir = json.loads(Path(ruta).read_text(encoding="utf-8")), raiz_produccion(ruta)
    r = carpeta_render(pdir) / "shorts"
    r.mkdir(exist_ok=True)
    for s in plan["shorts"]:
        if solo and s["id"] not in solo:
            continue
        audio_dir, guion = pdir / "recursos/audio/shorts" / s["id"], guion_short(s)
        if not ENSAYO:
            previo = audio_dir / "guion.md"
            if not (audio_dir / "narracion.wav").exists() or not previo.exists() or previo.read_text(encoding="utf-8") != guion:
                audio_dir.mkdir(parents=True, exist_ok=True)
                previo.write_text(guion, encoding="utf-8")
                subprocess.run(["/tmp/cbenv/bin/python", str(RAIZ / "scripts/narrar.py"), str(previo), str(audio_dir)], check=True)
        sub = {"entrada": 0.3, "cola": 2.6, "planos": s["planos"] + [
            {"id": "cierre", "par": len(s["parrafos"]) - 1, "desde": "fin", "animacion": True, "capas": [
                {"t": "txt", "texto": s.get("cierre", "Episodio completo en el canal"), "tam": 92, "ancho": 0.8, "y": 0.34, "resalta": ["canal"]},
                {"t": "fig", "x": 0.5, "y": 0.70, "h": 0.52, "pose": {"boca": "sonrisa", "brazo": 50}, "gesto": "senala"}]}]}
        audio, tiempos = preparar(sub, pdir, audio_dir, guion, r / f"planos_{s['id']}")
        CEREBRO.update(marco=marco_short(s["titulo"]), titulo=s["titulo"])
        if carpeta:
            guardar_fotogramas(carpeta, s["id"] + "-")
            continue
        dur = CEREBRO["cal"][-1][1] / FPS
        if not 20 <= dur <= 60:
            raise SystemExit(f"{s['id']}: dura {dur:.1f} s; debe estar entre 20 y 60 s.")
        montar(audio, r / f"{pdir.name}-{s['id']}.mp4")
        montaje.subtitulos(tiempos, 0.3, r / f"{pdir.name}-{s['id']}.srt", 36, 22)


def guardar_fotogramas(carpeta, pref="", solo=None):
    Path(carpeta).mkdir(parents=True, exist_ok=True)
    for k, p in enumerate(CEREBRO["planos"]):
        if solo is None or p["id"] in solo:
            pintar_plano(k, 0.93).save(Path(carpeta) / f"{pref}{p['id']}.jpg", quality=88)


def fotogramas(ruta, carpeta, solo):
    plan, pdir = json.loads(Path(ruta).read_text(encoding="utf-8")), raiz_produccion(ruta)
    if "shorts" in plan:
        return shorts(ruta, solo, carpeta)
    preparar(plan, pdir, pdir / "recursos/audio", (pdir / "06-guion/guion.md").read_text(encoding="utf-8"), carpeta_render(pdir) / "planos")
    guardar_fotogramas(carpeta, "", solo)


def storyboard(ruta):
    """Tabla de planos generada desde el plan de montaje: el storyboard nunca se desfasa del vídeo."""
    plan, pdir = json.loads(Path(ruta).read_text(encoding="utf-8")), raiz_produccion(ruta)
    _, tiempos = preparar(plan, pdir, pdir / "recursos/audio", (pdir / "06-guion/guion.md").read_text(encoding="utf-8"), pdir)
    out = ["| # | Tiempo | Guion (desde) | En pantalla | Imagen real | Grado |", "|---|---|---|---|---|---|"]
    nombres = {"fig": lambda c: c.get("nombre") or c.get("quien", "cronista").capitalize(), "obj": lambda c: c["o"], "txt": lambda c: f"texto «{c['texto']}»",
               "cita": lambda c: f"cita «{c['texto'][:60]}»", "ficha": lambda c: f"ficha «{c['titulo']}»", "sello": lambda c: f"sello «{c['texto']}»",
               "linea": lambda c: "línea de tiempo", "mapa": lambda c: "mapa", "hilo": lambda c: "hilo rojo", "palimpsesto": lambda c: "transición palimpsesto"}
    vista = None
    for p, (a, _) in zip(plan["planos"], CEREBRO["cal"]):
        par = tiempos[p["par"]]
        if par["seccion"] != vista:
            vista = par["seccion"]
            out.append(f"| **{vista}. {plan['capitulos'][vista - 1]}** ||||||")
        texto = {"fin": "(tras el párrafo)", None: " ".join(par["texto"].split()[:7])}.get(p.get("desde"), p.get("desde"))
        capas = [nombres[c["t"]](c) for c in p.get("capas", []) if c["t"] != "img"] + ([f"cartel «{p['cartel']}»"] if p.get("cartel") else [])
        imgs = [f"`{Path(c['img']).name}`" for c in p.get("capas", []) if c["t"] == "img"]
        g = p.get("grado") or "—"
        g = g if isinstance(g, str) else " → ".join(x[0] for x in g)
        out.append(f"| {p['id']} | {montaje.hms(a / FPS, srt=False)} | {texto} | {'; '.join(capas).replace(chr(10), ' ').replace('|', '/') or '—'} | {', '.join(imgs) or '—'} | {g} |")
    destino = pdir / "07-storyboard/planos.md"
    aviso = "tiempos estimados a 150 palabras/min; se recalculan con la voz" if ENSAYO else "tiempos de la narración final"
    destino.write_text(f"# Planos — {pdir.name}\n\nGenerado por `scripts/animado.py storyboard` desde `09-edicion/montaje.json` ({aviso}).\n\n" + "\n".join(out) + "\n", encoding="utf-8")
    print("✔", destino.relative_to(RAIZ))


def main():
    global ENSAYO
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("orden", choices=("video", "shorts", "storyboard", "fotogramas", "miniaturas"))
    ap.add_argument("plan")
    ap.add_argument("carpeta", nargs="?")
    ap.add_argument("--solo")
    ap.add_argument("--ensayo", action="store_true")
    a = ap.parse_args()
    ENSAYO = a.ensayo
    solo = set(a.solo.split(",")) if a.solo else None
    if a.orden == "video":
        video(a.plan, solo)
    elif a.orden == "shorts":
        shorts(a.plan, solo)
    elif a.orden == "miniaturas":
        miniaturas(a.plan)
    elif a.orden == "fotogramas":
        fotogramas(a.plan, a.carpeta, solo)
    else:
        storyboard(a.plan)


if __name__ == "__main__":
    main()
