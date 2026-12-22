"""Preauditoría automática (etapas 5 y 10): hace las comprobaciones mecánicas antes de llamar al auditor.

El auditor (subagente, caro y lento) recibe este informe y dedica su tiempo solo a lo que exige criterio:
verificar cifras y citas contra la fuente original, grados de evidencia, originalidad, narrativa y políticas.

Uso:  python3 scripts/preauditoria.py <ID> [--etapa 10] [--sin-audio]
Salida: producciones/<ID>/<NN-etapa>/preauditoria.md (+ código de salida 1 si hay FALLAS).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from estudio import core  # noqa: E402

MARCAS = re.compile(r"\b(?i:pendiente|por confirmar|completar)\b|\b(?:TODO|TBD|XXX)\b|R-\?|◌|\[\[|\?\?")
NUM = re.compile(r"\b\d{1,3}(?:[.\u202f ]\d{3})+\b|\b\d+(?:,\d+)?\b")
ESCRITOS = {"cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez", "once", "doce",
            "veinte", "treinta", "cien", "mil", "noventa", "quinientos"}


class Informe:
    def __init__(self):
        self.filas = []  # (estado, area, texto)

    def ok(self, area, txt):
        self.filas.append(("OK", area, txt))

    def aviso(self, area, txt):
        self.filas.append(("AVISO", area, txt))

    def falla(self, area, txt):
        self.filas.append(("FALLA", area, txt))

    def cuenta(self, estado):
        return sum(f[0] == estado for f in self.filas)


# ---------------------------------------------------------------- utilidades
def leer(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.exists() else ""


def segundos(ts: str) -> float:
    h, m, s = ts.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def duracion(video: Path) -> float | None:
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                           capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip())
    except Exception:
        return None


def dimensiones(video: Path):
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", str(video)], capture_output=True, text=True, timeout=60)
        w, h = r.stdout.strip().split(",")[:2]
        return int(w), int(h)
    except Exception:
        return None


def sonoridad(video: Path):
    """LUFS integrado y pico verdadero (dBTP) con el filtro ebur128 de ffmpeg."""
    try:
        r = subprocess.run(["ffmpeg", "-nostats", "-hide_banner", "-i", str(video), "-af", "ebur128=peak=true",
                            "-f", "null", "-"], capture_output=True, text=True, timeout=900)
        resumen = r.stderr[r.stderr.rfind("Summary:"):]
        i = re.search(r"I:\s+(-?[\d.]+) LUFS", resumen)
        pk = re.search(r"Peak:\s+(-?[\d.]+) dBFS", resumen)
        return (float(i.group(1)) if i else None, float(pk.group(1)) if pk else None)
    except Exception:
        return (None, None)


def cues_srt(texto: str):
    out = []
    for bloque in re.split(r"\n\s*\n", texto.strip()):
        ls = bloque.strip().splitlines()
        if len(ls) >= 3 and "-->" in ls[1]:
            a, b = [x.strip() for x in ls[1].split("-->")]
            out.append((segundos(a), segundos(b), ls[2:]))
    return out


def afirmaciones(expediente: str) -> dict:
    """AF-xxx -> (texto, grado, fuentes) desde la tabla del expediente."""
    af = {}
    for linea in expediente.splitlines():
        m = re.match(r"\|\s*(AF-\d+[a-z]?)\s*\|(.+)", linea)
        if m:
            celdas = [c.strip() for c in m.group(2).split("|")]
            af[m.group(1)] = (celdas[0] if celdas else "", celdas[1] if len(celdas) > 1 else "",
                              celdas[2] if len(celdas) > 2 else "")
    return af


def parrafos_guion(guion: str):
    """Párrafos narrados (no títulos, marcas ni citas) con las AF de la línea `> [AF-…]` que los sigue."""
    out, bloque, dentro = [], [], False
    for linea in guion.splitlines() + [""]:
        s = linea.strip()
        if s.startswith("#"):
            dentro = bool(re.match(r"##\s*\d+\.", s))  # solo las secciones numeradas del guion narrado
        if not dentro:
            bloque = []
            continue
        if s.startswith(">"):
            refs = re.findall(r"AF-\d+[a-z]?", s)
            texto = " ".join(bloque).strip()
            if texto:
                out.append((texto, refs))
            bloque = []
        elif not s or s.startswith(("#", "---", "**", "`[")) or s.startswith("|"):
            if bloque:
                out.append((" ".join(bloque).strip(), []))
            bloque = []
        else:
            bloque.append(s)
    return [(re.sub(r"`\[[^\]]*\]`", "", t).strip(), r) for t, r in out if len(t) > 40]


def numeros(texto: str) -> set:
    t = re.sub(r"`\[[^\]]*\]`|\[AF-[^\]]*\]", "", texto)
    t = re.sub(r"\b[IVXLC]+\b", "", t)  # siglos en romanos: los revisa el auditor
    return {n.replace("\u202f", ".").replace(" ", ".") for n in NUM.findall(t)}


# ---------------------------------------------------------------- comprobaciones
def comprobar_texto(inf, pdir: Path, etapa: int):
    exp = leer(pdir / "05-expediente" / "expediente.md")
    af = afirmaciones(exp)
    if not af:
        inf.falla("Expediente", "No se encontró la tabla de afirmaciones AF-… en 05-expediente/expediente.md")
        return [], af
    sin_grado = [k for k, (_, g, _) in af.items() if not re.search(r"\b(H|I|Hp|L)\b|^Precaución", g.replace("*", ""))]  # «Precaución»: aviso, no afirmación
    sin_fuente = [k for k, (_, _, f) in af.items() if not f or f in ("—", "-")]
    (inf.falla if sin_grado else inf.ok)("Expediente", f"{len(af)} afirmaciones; sin grado válido: {', '.join(sin_grado) or 'ninguna'}")
    (inf.aviso if sin_fuente else inf.ok)("Expediente", f"Afirmaciones sin fuente: {', '.join(sin_fuente) or 'ninguna'}")
    for nombre in ("05-expediente/expediente.md",) + (("06-guion/guion.md", "09-edicion/metadatos.md") if etapa >= 10 else ()):
        txt = leer(pdir / nombre)
        if not txt and etapa >= 10:
            inf.falla("Archivos", f"Falta {nombre}")
            continue
        malas = [(i + 1, m.group(0)) for i, l in enumerate(txt.splitlines()) for m in [MARCAS.search(l)] if m
                 and "pendientes" not in l.lower() and not l.lstrip().startswith(">")]
        if malas:
            inf.aviso("Marcas", f"{nombre}: {len(malas)} líneas con marcas — " + "; ".join(f"l.{n} «{w}»" for n, w in malas[:6])
                      + (" …" if len(malas) > 6 else ""))
        else:
            inf.ok("Marcas", f"{nombre}: sin marcas de trabajo pendiente")
    if etapa < 10:
        return [], af
    guion = leer(pdir / "06-guion" / "guion.md")
    pars = parrafos_guion(guion)
    sin_ref = [t[:60] for t, r in pars if not r]
    (inf.falla if sin_ref else inf.ok)("Guion", f"{len(pars)} párrafos narrados; sin referencia AF: {len(sin_ref)}"
                                       + (" — " + " | ".join(f"«{s}…»" for s in sin_ref[:4]) if sin_ref else ""))
    citadas = {r for _, rs in pars for r in rs}
    inexist = sorted(citadas - set(af))
    (inf.falla if inexist else inf.ok)("Guion", f"AF citadas que no existen en el expediente: {', '.join(inexist) or 'ninguna'}")
    # cifras: cada número del párrafo debe aparecer en el texto de alguna de sus AF
    cifras = []
    for texto, refs in pars:
        base = " ".join(" ".join(af.get(r, ("", "", ""))) for r in refs)
        nums_base = numeros(base) | {n.replace(".", "") for n in numeros(base)}
        for n in sorted(numeros(texto)):
            hallada = n in nums_base or n.replace(".", "") in nums_base
            cifras.append((n, texto[:70], ", ".join(refs) or "—", hallada))
    no = [c for c in cifras if not c[3]]
    (inf.aviso if no else inf.ok)("Cifras", f"{len(cifras)} cifras en el guion; {len(cifras) - len(no)} coinciden con su AF; "
                                  f"{len(no)} no aparecen en la AF citada (ver tabla)")
    return cifras, af


def comprobar_aportes(inf, con, pid):
    pend = core.aportes_pendientes(con, pid)
    (inf.falla if pend else inf.ok)("Director", f"Aportes sin resolver: {', '.join(a['id'] for a in pend) or 'ninguno'}")


def comprobar_recursos(inf, con, pid, pdir: Path):
    filas = con.execute("SELECT * FROM recursos WHERE produccion_id=?", (pid,)).fetchall()
    sin_lic = [r["id"] for r in filas if not (r["licencia"] or "").strip()]
    sin_url = [r["id"] for r in filas if r["origen"] != "propio" and not r["url_fuente"]]
    ia = [r for r in filas if r["origen"] == "ia" or r["es_recreacion"]]
    (inf.falla if sin_lic else inf.ok)("Recursos", f"{len(filas)} recursos registrados; sin licencia: {', '.join(sin_lic) or 'ninguno'}")
    (inf.aviso if sin_url else inf.ok)("Recursos", f"Sin URL de procedencia: {', '.join(sin_url) or 'ninguno'}")
    registrados = {Path(r["archivo"]).name for r in filas if r["archivo"]}
    mj = pdir / "09-edicion" / "montaje.json"
    if not mj.exists():
        return
    plan = json.loads(leer(mj))
    usados, faltan, sin_credito, sin_reg, recre = set(), [], [], [], []
    for p in plan.get("planos", []):
        capas = [c["img"] for c in p.get("capas", []) if c.get("img")]  # formato animado (scripts/animado.py)
        imgs = [p.get("img"), (p.get("transicion_a") or {}).get("img"), p.get("fondo_img"), *capas]
        for img in filter(None, imgs):
            usados.add(img)
            if not (pdir / img).exists():
                faltan.append(f"{p['id']}:{Path(img).name}")
            if Path(img).name not in registrados:
                sin_reg.append(f"{p['id']}:{Path(img).name}")
        if (p.get("img") or capas) and not p.get("fuente"):
            sin_credito.append(p["id"])
        if p.get("ia") or p.get("recreacion"):
            recre.append(p)
    if "animado" in plan.get("motor", ""):
        dibujo = [p["id"] for p in plan["planos"] if any(c["t"] in ("fig", "obj", "mapa") for c in p.get("capas", [])) and p.get("animacion") is False]
        (inf.falla if dibujo else inf.ok)("Rótulos", f"Planos con dibujo propio sin rótulo ANIMACIÓN: {', '.join(dibujo) or 'ninguno'}")
        (inf.ok if any(p.get("aviso") for p in plan["planos"][:2]) else inf.falla)("Rótulos", "Aviso inicial «Las escenas animadas son ilustraciones»")
    (inf.falla if faltan else inf.ok)("Montaje", f"{len(plan.get('planos', []))} planos, {len(usados)} imágenes; faltan en disco: {', '.join(faltan[:6]) or 'ninguna'}")
    (inf.falla if sin_reg else inf.ok)("Montaje", f"Imágenes usadas sin registrar con `recurso`: {', '.join(sorted(set(sin_reg))[:6]) or 'ninguna'}")
    (inf.aviso if sin_credito else inf.ok)("Montaje", f"Planos de imagen sin crédito en pantalla: {', '.join(sin_credito) or 'ninguno'}")
    sin_rot = [p["id"] for p in recre if "recreaci" not in json.dumps(p, ensure_ascii=False).lower()]
    if ia or recre:
        (inf.falla if sin_rot else inf.ok)("IA", f"{len(ia)} recursos IA; planos de recreación sin rótulo «Recreación»: {', '.join(sin_rot) or 'ninguno'}")
    else:
        inf.ok("IA", "No hay recursos ni planos generados con IA")
    meta = leer(pdir / "09-edicion" / "metadatos.md").lower()
    if ia and "recreaci" not in meta:
        inf.falla("IA", "Hay recursos IA y la descripción no lo indica")


def comprobar_render(inf, pdir: Path, con_audio=True):
    r = pdir / "render"
    master = r / "master.mp4"
    if not master.exists():
        inf.falla("Render", "No existe render/master.mp4")
        return
    d = duracion(master)
    inf.ok("Render", f"master.mp4: {d:.1f} s ({int(d // 60)}:{int(d % 60):02d})" if d else "master.mp4 sin duración legible")
    if con_audio:
        lufs, pico = sonoridad(master)
        if lufs is None:
            inf.aviso("Audio", "No se pudo medir la sonoridad")
        else:
            (inf.ok if -18 <= lufs <= -13 else inf.aviso)("Audio", f"Sonoridad {lufs:.1f} LUFS (objetivo −16 ± 2)")
            if pico is not None:
                (inf.falla if pico > -0.5 else inf.ok)("Audio", f"Pico {pico:.1f} dBFS (máx. −1)")
    srt = r / "subtitulos.srt"
    if srt.exists():
        cs = cues_srt(leer(srt))
        largas = sum(len(l) > 42 for _, _, ls in cs for l in ls)
        cortas = sum(b - a < 1.0 for a, b, _ in cs)
        tres = sum(len(ls) > 2 for _, _, ls in cs)
        solap = sum(cs[i][1] > cs[i + 1][0] + 0.01 for i in range(len(cs) - 1))
        fuera = sum(b > (d or 1e9) + 0.5 for _, b, _ in cs)
        estado = inf.falla if (solap or fuera) else (inf.aviso if (largas or cortas) else inf.ok)
        estado("Subtítulos", f"{len(cs)} subtítulos; líneas > 42 car.: {largas}; < 1 s: {cortas}; de 3 líneas: {tres}; "
                             f"solapados: {solap}; fuera del vídeo: {fuera}")
    caps = leer(r / "capitulos.txt") or ""
    tiempos = re.findall(r"^(\d+):(\d{2})", caps, re.M)
    if tiempos:
        ss = [int(m) * 60 + int(s) for m, s in tiempos]
        ok = ss[0] == 0 and len(ss) >= 3 and all(b - a >= 10 for a, b in zip(ss, ss[1:]))
        (inf.ok if ok else inf.falla)("Capítulos", f"{len(ss)} capítulos; empieza en 0:00, ≥ 3 y ≥ 10 s cada uno: {'sí' if ok else 'NO'}")
        meta = leer(pdir / "09-edicion" / "metadatos.md")
        no_desc = [f"{m}:{s}" for m, s in tiempos if f"{m}:{s}" not in meta]
        (inf.aviso if no_desc else inf.ok)("Capítulos", f"Tiempos que no figuran en la descripción: {', '.join(no_desc) or 'ninguno'}")
    for v in sorted((r / "shorts").glob("*.mp4")) if (r / "shorts").exists() else []:
        dv, dim = duracion(v), dimensiones(v)
        bien = dv is not None and 20 <= dv <= 60 and dim == (1080, 1920)
        (inf.ok if bien else inf.falla)("Shorts", f"{v.name}: {dv or 0:.1f} s, {dim[0] if dim else '?'}×{dim[1] if dim else '?'} (20–60 s, 1080×1920)")
    for m in sorted((r / "miniaturas").glob("*.jpg")) if (r / "miniaturas").exists() else []:
        kb = m.stat().st_size / 1024
        (inf.ok if kb < 2048 else inf.falla)("Miniaturas", f"{m.name}: {kb:.0f} KB (máx. 2 MB)")


def comprobar_metadatos(inf, pdir: Path):
    meta = leer(pdir / "09-edicion" / "metadatos.md")
    if not meta:
        return
    t = re.search(r"\|\s*Título definitivo[^|]*\|\s*([^|]+)\|", meta)
    if t:
        n = len(t.group(1).strip())
        (inf.ok if n <= 100 else inf.falla)("Metadatos", f"Título: {n} caracteres (máx. 100; ideal ≤ 70)")
    d = re.search(r"## Descripción\s*```\n(.*?)```", meta, re.S)
    if d:
        n = len(d.group(1))
        (inf.ok if n <= 5000 else inf.falla)("Metadatos", f"Descripción: {n} caracteres (máx. 5000)")
        (inf.ok if "<" not in d.group(1) and ">" not in d.group(1) else inf.falla)("Metadatos", "Descripción sin < ni > (YouTube los rechaza)")
    e = re.search(r"\|\s*Etiquetas\s*\|\s*([^|]+)\|", meta)
    if e:
        n = len(e.group(1).strip())
        (inf.ok if n <= 500 else inf.falla)("Metadatos", f"Etiquetas: {n} caracteres (máx. 500)")


# ---------------------------------------------------------------- informe
def escribir(inf, cifras, pid, etapa, salida: Path):
    icon = {"OK": "✔", "AVISO": "⚠", "FALLA": "✖"}
    out = [f"# Preauditoría automática — {pid} · etapa {etapa}", "",
           f"Generada {core.ahora()} por `scripts/preauditoria.py`. **{inf.cuenta('FALLA')} fallas · {inf.cuenta('AVISO')} avisos · "
           f"{inf.cuenta('OK')} correctas.**", "",
           "Lo que este informe da por comprobado, el auditor **no lo repite**. Él se ocupa de lo que exige criterio "
           "(ver «Para el auditor», al final).", "",
           "| | Área | Resultado |", "|---|---|---|"]
    orden = {"FALLA": 0, "AVISO": 1, "OK": 2}
    for e, a, t in sorted(inf.filas, key=lambda f: orden[f[0]]):
        out.append(f"| {icon[e]} | {a} | {t.replace('|', '/')} |")
    if cifras:
        out += ["", "## Cifras del guion", "",
                "✔ = el número aparece en el texto de la AF citada (el auditor solo comprueba que la AF coincide con la fuente). "
                "✖ = no aparece: el auditor lo verifica primero.", "",
                "| | Cifra | Párrafo | AF |", "|---|---|---|---|"]
        for n, txt, refs, ok in sorted(cifras, key=lambda c: c[3]):
            out.append(f"| {'✔' if ok else '✖'} | {n} | «{txt.replace('|', '/')}…» | {refs} |")
    out += ["", "## Para el auditor (lo que no se automatiza)", "",
            "1. Las cifras ✖ de la tabla, y que las AF con cifras ✔ coinciden con su fuente original (100 % de cifras y citas).",
            "2. Una muestra del 20 % de las afirmaciones H/I contra la fuente; que las fuentes existen.",
            "3. Grados de evidencia bien reflejados en la narración y en pantalla; controversias reales y atribuidas.",
            "4. Originalidad (≥ 3 elementos fuera de Wikipedia), paráfrasis, enfoque frente a la competencia.",
            "5. Narrativa, promesa del título y la miniatura, políticas de YouTube (consultar la fecha de cada política).",
            "6. Aportes del Director bien atribuidos (el informe solo comprueba que están resueltos).",
            "7. Revisión visual por muestreo: los fotogramas que el auditor elija, no el vídeo entero."]
    salida.write_text("\n".join(out) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pid")
    ap.add_argument("--etapa", type=int, default=10, choices=(5, 10))
    ap.add_argument("--sin-audio", action="store_true", help="omite la medición de sonoridad (la más lenta)")
    a = ap.parse_args(argv)
    con = core.conectar()
    pdir = core.RAIZ / "producciones" / a.pid
    inf = Informe()
    cifras, _ = comprobar_texto(inf, pdir, a.etapa)
    if a.etapa >= 10:
        comprobar_aportes(inf, con, a.pid)
        comprobar_recursos(inf, con, a.pid, pdir)
        comprobar_render(inf, pdir, not a.sin_audio)
        comprobar_metadatos(inf, pdir)
    salida = core.carpeta_etapa(a.pid, a.etapa) / "preauditoria.md"
    escribir(inf, cifras, a.pid, a.etapa, salida)
    print(f"{salida.relative_to(core.RAIZ)}: {inf.cuenta('FALLA')} fallas · {inf.cuenta('AVISO')} avisos · {inf.cuenta('OK')} correctas")
    return 1 if inf.cuenta("FALLA") else 0


if __name__ == "__main__":
    sys.exit(main())
