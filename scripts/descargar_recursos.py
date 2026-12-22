"""Descarga y registra las imágenes de archivo de una producción.

Uso: python3 scripts/descargar_recursos.py <ID> [--sin-registrar]
Lee producciones/<ID>/07-storyboard/recursos.json, guarda cada imagen en `carpeta` como JPG (máx. 3000 px de lado)
y la registra una sola vez con `python3 -m estudio recurso`. Las que no tienen `url` se descargan a mano: el
script solo indica cuáles faltan. Repetible: no vuelve a bajar lo que ya está.
"""
import io
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from estudio import core  # noqa: E402

Image.MAX_IMAGE_PIXELS = 400_000_000


def main(pid, registrar=True):
    pdir = RAIZ / "producciones" / pid
    plan = json.loads((pdir / "07-storyboard/recursos.json").read_text(encoding="utf-8"))
    destino = pdir / plan["carpeta"]
    destino.mkdir(parents=True, exist_ok=True)
    con = core.conectar()
    ya = {Path(r["archivo"]).name for r in con.execute("SELECT archivo FROM recursos WHERE produccion_id=?", (pid,)) if r["archivo"]}
    faltan = []
    for r in plan["recursos"]:
        f = destino / r["archivo"]
        if not f.exists() and r["url"]:
            try:
                pet = urllib.request.Request(r["url"], headers={"User-Agent": "Mozilla/5.0 (compatible; descarga-recursos/1.0)"})
                im = Image.open(io.BytesIO(urllib.request.urlopen(pet, timeout=120).read())).convert("RGB")
                im.thumbnail((3000, 3000), Image.LANCZOS)
                im.save(f, quality=93)
                print(f"✔ {f.name} {im.width}×{im.height}")
                time.sleep(1)
            except Exception as e:  # sigue con las demás y lo informa al final
                print(f"✖ {f.name}: {e}")
        if not f.exists():
            faltan.append(r)
        elif registrar and f.name not in ya:
            subprocess.run([sys.executable, "-m", "estudio", "recurso", pid, "imagen", "--origen", r["origen"], "--licencia", r["licencia"],
                            "--proveedor", r["proveedor"], "--url", r["pagina"], "--archivo", str(f.relative_to(RAIZ))], check=True, cwd=RAIZ)
    for r in plan["recursos"]:
        if r.get("mirar"):
            print(f"👁 {r['archivo']}: {r['mirar']}")
    for r in faltan:
        print(f"FALTA {r['archivo']} → {r['pagina']}")
    return 1 if faltan else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], "--sin-registrar" not in sys.argv))
