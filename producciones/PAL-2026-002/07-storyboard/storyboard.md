# Storyboard — PAL-2026-002 · La Donación de Constantino y Lorenzo Valla

**Etapa 7 · Productor · v1 · 22-dic-2026** · Sobre `06-guion/guion.md` v1 · Formato "Palimpsesto animado" (DIR-GENERAL-PAL-02)

- **Planos:** 104, uno por uno en [`planos.md`](planos.md). Esa tabla se genera desde `09-edicion/montaje.json`, que es la fuente única: para cambiar un plano se edita el JSON.
- **Sincronía:** cada plano y cada elemento entra con una palabra del guion (`"en": "@Constantinopla"`), no con un segundo fijo. Al llegar la voz, todo se recoloca solo.
- **Imágenes reales:** 16, con licencia y origen en [`recursos.json`](recursos.json). Trece se descargan con `python3 scripts/descargar_recursos.py PAL-2026-002`; tres van a mano (dos páginas de Henderson 1912 y la portada de Basilea 1519).
- **Prompts de IA:** ninguno. Todo lo que no existe se dibuja por código (`scripts/personaje.py`, `scripts/objetos.py`). Gasto externo previsto: **0 USD**.
- **Mapas:** costa actual de Natural Earth (dominio público). No se dibujan fronteras históricas.

## Decisiones

| Tema | Decisión |
|---|---|
| Aspecto de los personajes | Caricaturas genéricas con rótulo ANIMACIÓN; el expediente no documenta el aspecto de nadie |
| Moneda "Concordia orbis" | Dibujada, con el rótulo "no es una pieza real". No se buscó una pieza auténtica |
| Otón III, Cusa, Whitford | Solo paráfrasis, rotuladas (HAL-01) |
| Tumba de Valla | No se muestra ningún monumento (HAL-11) |
| Bromas con comillas (planos 24 y 36) | Rotuladas "Paráfrasis, no es una cita" |
| Carta de Lutero | No se muestra: licencia de la digitalización sin comprobar |
| Sala de Constantino | Foto histórica del Rijksmuseum (CC0) y detalle CC0 |
| Título del episodio (plano 11) | Usa T1. Si se elige otro título en la etapa 9, cambiar también ese plano |

## Pendiente ◌ para la etapa 8

1. **Frescos de Santi Quattro Coronati (planos 12, 16, 20, 21, 27 y miniatura B).** La foto es CC BY 3.0, pero la ley italiana de bienes culturales puede exigir permiso para usos comerciales. El DM 108/2024 amplió los casos gratuitos; el resumen consultado ([Finestre sull'Arte](https://www.finestresullarte.info/attualita/riproduzione-immagini-beni-culturali-cambia-disciplina-aumentano-gratuita)) habla de publicaciones y no menciona vídeo ni YouTube. **Riesgo sin resolver:** va en la Ficha de la etapa 11.
2. Ver cada imagen descargada y ajustar `recorte` y `marcas` (planos 03, 21, 50, 51 y 55). Las posiciones se eligieron sin poder verlas.
3. Identificar la edición de `portada_tratado.jpg` antes de acreditarla.
4. Duración: el ensayo mudo a 150 palabras/min da 13:16. Chatterbox midió ≈ 238 palabras/min en las muestras, así que el vídeo podría quedar en 9–10 min. Comprobar también que la voz no se salta palabras.
