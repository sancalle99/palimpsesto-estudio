"""Formato animado: tiempos por palabra, subtítulos dinámicos, texto locutable y coherencia de los planes."""
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import animado  # noqa: E402
import narrar  # noqa: E402


class TestNarracion(unittest.TestCase):
    def test_cifras_y_romanos(self):
        casos = {"en 1440": "en mil cuatrocientos cuarenta", "el año 1001": "el año mil uno", "año 337": "año trescientos treinta y siete",
                 "siglos XII y XIII": "siglos doce y trece", "siglo IX": "siglo nueve", "papa León IX": "papa León noveno",
                 "Alfonso V de Aragón": "Alfonso quinto de Aragón", "Otón III": "Otón tercero", "león X.": "león X."}
        for a, b in casos.items():
            self.assertEqual(narrar.locutable(a), b)

    def test_negritas(self):
        g = "## 1. A\n\n`[X]` Hola **Lorenzo Valla** y ***Constitutum***.\n"
        self.assertEqual(narrar.negritas(g), [{"lorenzo", "valla", "constitutum"}])
        self.assertEqual(narrar.secciones(g)[0][1], ["Hola Lorenzo Valla y Constitutum."])


class TestTiempos(unittest.TestCase):
    PAR = {"texto": "Dirigida al papa León X. Escondido en un monte, dice.", "ini": 10.0, "fin": 14.0}

    def test_palabras_cubren_el_parrafo(self):
        ps = animado.palabras(self.PAR)
        self.assertAlmostEqual(ps[0][1], 10.0)
        self.assertAlmostEqual(ps[-1][2], 14.0)

    def test_buscar_ignora_tildes_y_signos(self):
        self.assertGreater(animado.buscar(self.PAR, "leon x"), 10.0)
        with self.assertRaises(SystemExit):
            animado.buscar(self.PAR, "no está")

    def test_subtitulos(self):
        g = [" ".join(w for w, _ in items) for _, _, items in animado.grupos(self.PAR, set())]
        self.assertIn("León X.", g)
        self.assertNotIn("Escondido en un", g)

    def test_hms_redondea_al_segundo_siguiente(self):
        self.assertEqual(animado.montaje.hms(61.9996), "00:01:02,000")
        self.assertEqual(animado.montaje.hms(2.04), "00:00:02,040")

    def test_silencios(self):
        t, cortes = animado.con_silencios([dict(self.PAR), dict(self.PAR, ini=15.0, fin=16.0)], {"0": 3})
        self.assertEqual(t[1]["ini"], 18.0)
        self.assertEqual(len(cortes), 1)


class TestPlanes(unittest.TestCase):
    """Todo plan del formato animado resuelve sus entradas («@palabras») contra el texto y rotula sus dibujos."""
    def test_planes(self):
        animado.ENSAYO = True
        for ruta in RAIZ.glob("producciones/*/09-edicion/*.json"):
            plan = json.loads(ruta.read_text(encoding="utf-8"))
            if "animado" not in plan.get("motor", "") or "miniaturas" in plan:
                continue
            pdir = ruta.parent.parent
            casos = [(plan, (pdir / "06-guion/guion.md").read_text(encoding="utf-8"))] if "planos" in plan else \
                [({"entrada": 0.3, "cola": 2, "planos": s["planos"]}, animado.guion_short(s)) for s in plan["shorts"]]
            for p, guion in casos:
                _, tiempos = animado.preparar(p, pdir, pdir, guion, pdir)
                ids = [x["id"] for x in p["planos"]]
                self.assertEqual(len(ids), len(set(ids)))
                for x, (a, b) in zip(p["planos"], animado.CEREBRO["cal"]):
                    self.assertLessEqual((b - a) / 25, 15, f"{ruta.name} {x['id']}: plano demasiado largo")
                    dibujo = any(c["t"] in ("fig", "obj", "mapa") for c in x["capas"])
                    self.assertFalse(dibujo and x.get("animacion") is False, f"{x['id']} sin rótulo ANIMACIÓN")
                    for c in x["capas"]:
                        self.assertFalse(c["t"] == "img" and not x.get("fuente"), f"{x['id']} sin crédito")
                        for v in (c.get("en"), c.get("sale"), c.get("en_abajo"), *[e[-1] for k in ("eventos", "puntos", "flechas") for e in c.get(k, [])]):
                            if isinstance(v, str) and v != "@fin":
                                t = animado.buscar(tiempos[x["par"]], v.lstrip("@")) + p["entrada"]
                                self.assertTrue(a / 25 - 0.5 <= t <= b / 25, f"{x['id']}: «{v}» suena fuera del plano")


if __name__ == "__main__":
    unittest.main()
