import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import preauditoria as pa  # noqa: E402

GUION = """# Guion
Narrador: voz del canal, DEC-0009, 24 de noviembre. Esto no se narra y no debe contarse.

## 1. Apertura (0:00-0:30)

El 14 de abril de 1229, un sacerdote termina de copiar un libro de oraciones y deja una nota al final.
> [AF-002]

En 1938 aparece un pigmento que no existía en la época en que se pintaron aquellas imágenes falsas.
> [AF-008]

## Notas
≈ 1.500 palabras de narración a 140 palabras por minuto, una nota de trabajo larga.
"""
EXP = """| AF-002 | Colofón del 14 de abril de 1229 | H | F1, F4 | — | — |
| AF-008 | Pigmento verde de ftalocianina en las falsificaciones | H | F5 | — | — |
| AF-009 | Sin grado | X | F2 | — | — |"""


class Preauditoria(unittest.TestCase):
    def test_solo_secciones_numeradas(self):
        pars = pa.parrafos_guion(GUION)
        self.assertEqual(len(pars), 2)
        self.assertEqual(pars[0][1], ["AF-002"])

    def test_cifras_contra_af(self):
        af = pa.afirmaciones(EXP)
        self.assertEqual(af["AF-009"][1], "X")
        pars = pa.parrafos_guion(GUION)
        base = " ".join(af["AF-002"])
        self.assertTrue({"14", "1229"} <= pa.numeros(base))
        self.assertIn("1938", pa.numeros(pars[1][0]))
        self.assertNotIn("1938", pa.numeros(" ".join(af["AF-008"])))

    def test_marcas(self):
        self.assertTrue(pa.MARCAS.search("dato pendiente de fuente"))
        self.assertTrue(pa.MARCAS.search("[DOCUMENTO: R-?]"))
        self.assertIsNone(pa.MARCAS.search("Todo lo que muestra aparece en el vídeo"))

    def test_srt(self):
        cs = pa.cues_srt("1\n00:00:01,000 --> 00:00:02,500\nHola\n\n2\n00:01:00,000 --> 00:01:01,000\nA\nB\n")
        self.assertEqual(len(cs), 2)
        self.assertAlmostEqual(cs[1][0], 60.0)
        self.assertEqual(cs[1][2], ["A", "B"])


if __name__ == "__main__":
    unittest.main()
