"""Comprueba que la narración dice todo el guion: transcribe cada fragmento (Whisper local) y lo compara con el texto.

Uso: /tmp/asr/bin/python scripts/verificar_voz.py producciones/<ID>/recursos/audio/fragmentos <guion.md> [<guion.md>…]
Informa de los fragmentos con palabras que faltan o sobran, y de los que van demasiado rápidos o tienen silencios largos.
Para repetir uno: añade {"<huella>": <otra semilla>} a tomas.json en la carpeta de la etapa 8 y vuelve a ejecutar narrar.py.
La transcripción también se equivoca (nombres propios, latín): los avisos se revisan antes de repetir una toma.
Guarda las transcripciones junto a cada fragmento (.txt), así que repetirlo solo revisa lo nuevo.
"""
import difflib
import re
import sys
import unicodedata
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrar  # noqa: E402

SR = 24000


def norma(t):
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn" or c == "\u0303")
    t = re.sub(r"\b\d{1,4}\b", lambda m: narrar.en_letras(int(m[0])), t)
    return re.findall(r"[a-z]+", unicodedata.normalize("NFC", t).replace("ñ", "n"))


def main(carpeta, *guiones):
    from faster_whisper import WhisperModel
    cache, modelo, malos = narrar.Cache(Path(carpeta).parent), None, 0
    frags = [narrar.locutable(f) for g in guiones for _, ps in narrar.secciones(Path(g).read_text(encoding="utf-8")) for p in ps for f in narrar.fragmentos(p)]
    for k, t in enumerate(frags, 1):
        r = cache.ruta(t)
        if not r.exists():
            continue
        a, txt = np.load(r), r.with_suffix(".txt")
        if not txt.exists():
            modelo = modelo or WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
            n = int(len(a) * 16000 / SR)
            b = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)
            txt.write_text(" ".join(s.text.strip() for s in modelo.transcribe(b, language="es", beam_size=3, condition_on_previous_text=False)[0]), encoding="utf-8")
        x, y = norma(t), norma(narrar.locutable(txt.read_text(encoding="utf-8")))
        dif = [(op, " ".join(x[i:j]), " ".join(y[m:n])) for op, i, j, m, n in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes()
               if op != "equal" and difflib.SequenceMatcher(None, "".join(x[i:j]), "".join(y[m:n])).ratio() < 0.6]
        env = np.sqrt(np.convolve(a ** 2, np.ones(1200) / 1200, "same"))[::1200] > 0.01  # tramos de 50 ms con voz
        pausa = max((len(s) for s in "".join("1" if e else "0" for e in env).split("1")), default=0) * 0.05
        ritmo = len(x) / (len(a) / SR) * 60
        if dif or pausa > 1.3 or ritmo > 215 or ritmo < 100:
            malos += 1
            print(f"{k:3} {narrar.huella(t)} {ritmo:4.0f} ppm  pausa {pausa:.1f} s  " + " · ".join(f"[{q}] ≠ [{w}]" for _, q, w in dif), flush=True)
    print(f"{malos} avisos en {len(frags)} fragmentos")


if __name__ == "__main__":
    main(*sys.argv[1:])
