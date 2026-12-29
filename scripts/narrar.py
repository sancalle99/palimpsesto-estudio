"""Genera la narración de un guion con la voz del canal. Local y gratis.

Motor por defecto: Chatterbox multilingüe "sobria" (MIT; DIR-GENERAL-PAL-02, DEC-0022).
Alternativa: Kokoro em_alex (DEC-0009) con NARRADOR=kokoro.
Uso (entornos que instala scripts/instalar_voces.sh):
    /tmp/cbenv/bin/python scripts/narrar.py producciones/<ID>/06-guion/guion.md producciones/<ID>/recursos/audio
    NARRADOR=kokoro /tmp/kenv/bin/python scripts/narrar.py ...
Genera un WAV por sección (`seccion_N.wav`), `narracion.wav` (todo, con postproceso de la biblia
visual) y `narracion.txt` (el texto exacto locutado, para subtítulos y auditoría) y `tiempos.json`
(inicio y fin de cada párrafo y de cada frase en segundos, para el montaje y los subtítulos).

Cada fragmento queda en caché (`recursos/audio/fragmentos/<huella>.npy`): repetir la orden solo sintetiza lo que cambió.
    --parte 1/2   sintetiza solo los fragmentos 1, 3, 5… y termina (para repartir el trabajo entre procesos)
    tomas.json    en la carpeta de la etapa 8, {"<huella>": semilla}: otra toma para un fragmento mal leído
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

import numpy as np

NARRADOR = os.environ.get("NARRADOR", "chatterbox")
VOZ, VELOCIDAD = "em_alex", 0.95                    # Kokoro
EXAGERACION, CFG, SEMILLA = 0.4, 0.5, 1504          # Chatterbox "sobria"
MAX_FRAGMENTO = 250                                 # caracteres por llamada a Chatterbox
RITMO_MAX, FRENO_MAX = 200, 0.86                    # palabras/min; un fragmento más rápido se frena, como mucho hasta ×0,86
PAUSA_FRASE, PAUSA_PARRAFO, PAUSA_SECCION = 0.18, 0.6, 1.4

# Solo afecta a la pronunciación; el texto del guion no cambia.
PRONUNCIACION = [
    (r"\bsiglos II o III\b", "siglos segundo o tercero"),
    (r"\bsiglo XIII\b", "siglo trece"), (r"\bsiglo XX\b", "siglo veinte"), (r"\bsiglo X\b", "siglo diez"),
    (r"\bJ\. L\. Heiberg\b", "jota ele Héiberg"), (r"\bHeiberg\b", "Héiberg"),
    (r"\bIoannes Myronas\b", "Ioánes Mirónas"), (r"\bMyronas\b", "Mirónas"),
    (r"\bSLAC\b", "Slac"), (r"\bChristie's\b", "Cristis"), (r"\blaches\b", "láches"),
    (r"\bWalters Art Museum\b", "Wólters Art Miúsiam"), (r"\bWilliam Noel\b", "Wíliam Nóel"),
    (r"\bKimba Wood\b", "Kimba Wud"), (r"\bPhysics Today\b", "Físics Tudéi"),
    (r"\bStomachion\b", "Estomájion"), (r"\bCreative Commons\b", "Criéitiv Cómons"),
    (r"\bSirieix\b", "Sirié"), (r"\bReviel Netz\b", "Reviel Nets"), (r"\bNetz\b", "Nets"),
    (r"\bKen Saito\b", "Ken Saíto"), (r"\bNatalie Tchernetska\b", "Natali Chernetska"),
    (r"\b17\.152\b", "diecisiete mil ciento cincuenta y dos"), (r"\b536\b", "quinientas treinta y seis"),
    # PAL-2026-002
    (r"\bConstitutum Constantini\b", "Constitútum Constantíni"), (r"\bConstitutum\b", "Constitútum"),
    (r"\bphrygium\b", "frígium"), (r"\bConcordia orbis\b", "Concórdia órbis"), (r"\budones\b", "udónes"),
    (r"\bColeman\b", "Cólman"), (r"\bJohannes Fried\b", "Yojánes Frid"), (r"\bFried\b", "Frid"),
    (r"\bDavid Whitford\b", "Déivid Uítford"), (r"\bReginald Pecock\b", "Réyinald Pícoc"),
    (r"\bUlrich von Hutten\b", "Úlrij fon Júten"), (r"\bHutten\b", "Júten"), (r"\bWittenberg\b", "Vítenberg"),
    (r"\bSpalatin\b", "Espalatín"), (r"\bRojas Donat\b", "Rojas Donát"),
    # PAL-2026-003
    (r"\bReis\b", "Réis"), (r"\bTopkapı\b", "Topkapí"), (r"\bPaul Kahle\b", "Pol Kále"), (r"\bKahle\b", "Kále"),
    (r"\bLeiden\b", "Láiden"), (r"\bAlmagià\b", "Almayá"), (r"\bCharles Hapgood\b", "Charls Jápgud"), (r"\bHapgood\b", "Jápgud"),
    (r"\bMallery\b", "Málery"), (r"\bPaul Heinrich\b", "Pol Jáinrij"), (r"\bmuharram\b", "mujárram"),
    (r"\bKav Friyo\b", "Kaf Fríyo"), (r"\bSano Saneyro\b", "Sano Sanéyro"), (r"\bOvo sano\b", "Ovo sáno"),
    (r"\byaferíes\b", "yaferíes"), (r"\bGuedes\b", "Guédes"),
]
ORDINALES = ["", "primero", "segundo", "tercero", "cuarto", "quinto", "sexto", "séptimo", "octavo", "noveno", "décimo"]
UNIDADES = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete "
            "dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete "
            "veintiocho veintinueve").split()
DECENAS = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
CENTENAS = ["", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos", "setecientos",
            "ochocientos", "novecientos"]


def en_letras(n: int) -> str:
    """Número de 0 a 9999 en palabras (años y cantidades): Chatterbox no lee bien las cifras."""
    if n < 30:
        return UNIDADES[n]
    if n < 100:
        return DECENAS[n // 10] + (f" y {UNIDADES[n % 10]}" if n % 10 else "")
    if n < 1000:
        return "cien" if n == 100 else CENTENAS[n // 100] + (f" {en_letras(n % 100)}" if n % 100 else "")
    miles = "mil" if n < 2000 else f"{en_letras(n // 1000)} mil"
    return miles + (f" {en_letras(n % 1000)}" if n % 1000 else "")


def romano(s: str) -> int:
    v = [{"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}[c] for c in s]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


def secciones(guion: str, crudo=False):
    """Devuelve [(título, [párrafos])] con solo el texto que dice el narrador (`crudo` conserva las negritas)."""
    out = []
    for bloque in re.split(r"^## ", guion, flags=re.M)[1:]:
        titulo, *lineas = bloque.split("\n")
        if not re.match(r"\d+\.", titulo):
            continue  # Aportes, Recuento…
        pars = []
        for l in lineas:
            l = l.strip()
            if not l or l.startswith((">", "|", "---", "#")):
                continue
            l = re.sub(r"`[^`]*`", "", l)          # marcas para el editor
            l = l.strip() if crudo else re.sub(r"[*_]", "", l).strip()     # cursivas
            if l:
                pars.append(l)
        out.append((titulo.strip(), pars))
    return out


VACIAS = {"el", "la", "los", "las", "de", "del", "que", "y", "o", "a", "en", "por", "para", "no", "von", "ser", "esta"}


def negritas(guion: str):
    """Por cada párrafo, el conjunto de palabras en **negrita** (la palabra clave del subtítulo dinámico), sin tildes."""
    plano = lambda w: re.sub(r"[^a-z0-9ñ]+", "", "".join(c for c in unicodedata.normalize("NFD", w.lower())
                                                       if unicodedata.category(c) != "Mn"))
    return [{plano(w) for m in re.findall(r"\*\*\*?(.+?)\*?\*\*", p) for w in m.split() if plano(w) not in VACIAS}
            for _, pars in secciones(guion, crudo=True) for p in pars]


def locutable(t: str) -> str:
    for a, b in PRONUNCIACION:
        t = re.sub(a, b, t)
    # siglos en cardinal ("siglos V o VI" → "cinco o seis"); reyes y papas en ordinal hasta X ("León IX" → "noveno")
    t = re.sub(r"\b([Ss]iglos?) ([IVXLC]+)(?: (o|y) ([IVXLC]+))?\b", lambda m: f"{m[1]} {en_letras(romano(m[2]))}"
               + (f" {m[3]} {en_letras(romano(m[4]))}" if m[4] else ""), t)
    t = re.sub(r"\b([A-ZÁÉÍÓÚ][a-záéíóúñ]+) (I{1,3}|IV|VI{0,3}|IX|X)\b", lambda m: f"{m[1]} {ORDINALES[romano(m[2])]}", t)
    return re.sub(r"\b\d{1,4}\b", lambda m: en_letras(int(m[0])), t)


def fragmentos(t: str):
    """Corta un párrafo en frases agrupadas de hasta MAX_FRAGMENTO caracteres."""
    out, cur = [], ""
    for f in re.split(r"(?<=[.!?…:;])\s+", t):
        if cur and len(cur) + len(f) + 1 > MAX_FRAGMENTO:
            out.append(cur)
            cur = f
        else:
            cur = f"{cur} {f}".strip()
    return out + [cur] if cur else out


def motor():
    """Devuelve (sintetizar(texto) -> array, frecuencia de muestreo)."""
    if NARRADOR == "kokoro":
        from kokoro import KPipeline
        pipe = KPipeline(lang_code="e")
        return (lambda t: np.concatenate([np.asarray(a) for _, _, a in pipe(t, voice=VOZ, speed=VELOCIDAD)])), 24000
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")

    def sintetizar(t, semilla=SEMILLA):
        torch.manual_seed(semilla)  # misma frase → misma toma
        return m.generate(t, language_id="es", exaggeration=EXAGERACION, cfg_weight=CFG).squeeze(0).cpu().numpy()
    return sintetizar, m.sr


def huella(texto):
    """Identifica un fragmento por el texto locutado y los ajustes de la voz."""
    voz = (VOZ, VELOCIDAD) if NARRADOR == "kokoro" else (EXAGERACION, CFG)
    return hashlib.sha1(repr((NARRADOR, voz, texto)).encode()).hexdigest()[:16]


class Cache:
    """Sintetiza cada fragmento una sola vez. El modelo solo se carga si falta alguno."""
    SR = 24000

    def __init__(self, salida):
        base = next((d for d in (salida, *salida.parents) if d.name == "audio"), salida)
        self.dir, self.voz = base / "fragmentos", None
        self.dir.mkdir(parents=True, exist_ok=True)
        self.tomas = {}
        for t in (self.dir / "tomas.json", *base.parent.parent.glob("08-*/tomas.json")):  # la de la etapa 8 está en git
            if t.exists():
                self.tomas.update(json.loads(t.read_text(encoding="utf-8")))

    def ruta(self, texto):
        h = huella(texto)
        return self.dir / (f"{h}-{self.tomas[h]}.npy" if h in self.tomas else f"{h}.npy")

    def __call__(self, texto):
        r = self.ruta(texto)
        if not r.exists():
            if self.voz is None:
                self.voz, sr = motor()
                assert sr == self.SR
            h = huella(texto)
            a = self.voz(texto, self.tomas[h]) if h in self.tomas else self.voz(texto)
            tmp = r.with_suffix(f".{os.getpid()}.tmp.npy")
            np.save(tmp, a)
            tmp.replace(r)
        return np.load(r)


def frenar(a, texto, sr):
    """Chatterbox acelera en algunos fragmentos (hasta 260 palabras/min): los acerca a RITMO_MAX sin cambiar el tono."""
    k = max(FRENO_MAX, min(1.0, RITMO_MAX * len(a) / sr / 60 / len(texto.split())))
    if k > 0.98:
        return a
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af", f"atempo={k:.3f}",
                        "-f", "f32le", "-"], input=a.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def main(guion_md, salida, parte=None):
    import soundfile as sf
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    sintetizar = Cache(salida)
    SR = sintetizar.SR
    if parte:
        i, n = map(int, parte.split("/"))
        todos = [locutable(f) for _, ps in secciones(Path(guion_md).read_text(encoding="utf-8")) for p in ps for f in fragmentos(p)]
        for k, f in enumerate(todos):
            if k % n == i - 1:
                a = sintetizar(f)
                print(f"{k + 1}/{len(todos)}  {len(a) / SR:5.1f} s  {f[:60]}", flush=True)
        return
    todo, texto, tiempos, t = [], [], [], 0.0
    for i, (titulo, pars) in enumerate(secciones(Path(guion_md).read_text(encoding="utf-8")), 1):
        sec = []
        texto.append(f"## {titulo}")
        for p in pars:
            texto.append(p)
            frases = []  # tiempos por frase: los subtítulos dinámicos y las entradas del montaje dependen de ellos
            for f in fragmentos(p):
                n = sum(len(x) for x in sec)
                sec.append(frenar(sintetizar(locutable(f)), locutable(f), SR))
                frases.append({"texto": f, "ini": round(t + n / SR, 3), "fin": round(t + (n + len(sec[-1])) / SR, 3)})
                sec.append(np.zeros(int(SR * PAUSA_FRASE)))
            sec.pop()
            tiempos.append({"seccion": i, "texto": p, "ini": frases[0]["ini"], "fin": frases[-1]["fin"], "frases": frases})
            sec.append(np.zeros(int(SR * PAUSA_PARRAFO)))
        sec = np.concatenate(sec)
        sf.write(salida / f"seccion_{i}.wav", sec, SR)
        todo += [sec, np.zeros(int(SR * PAUSA_SECCION))]
        t += (len(sec) + int(SR * PAUSA_SECCION)) / SR
        print(f"sección {i}: {len(sec) / SR:6.1f} s  {titulo}", flush=True)
    sf.write(salida / "narracion_cruda.wav", np.concatenate(todo), SR)
    (salida / "tiempos.json").write_text(json.dumps(tiempos, ensure_ascii=False, indent=1), encoding="utf-8")
    (salida / "narracion.txt").write_text("\n".join(texto) + "\n", encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(salida / "narracion_cruda.wav"), "-af",
                    "highpass=f=70,acompressor=threshold=-18dB:ratio=2.5,loudnorm=I=-16:TP=-1.5",
                    "-ar", "44100", str(salida / "narracion.wav")], check=True)
    (salida / "narracion_cruda.wav").unlink()
    print("✔", salida / "narracion.wav")


if __name__ == "__main__":
    main(*sys.argv[1:3], *([sys.argv[sys.argv.index("--parte") + 1]] if "--parte" in sys.argv else []))
