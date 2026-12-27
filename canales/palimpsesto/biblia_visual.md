# Biblia visual — Palimpsesto (v1 "Palimpsesto animado", 13-dic-2026)

Vigente por decisión del Director DIR-GENERAL-PAL-02 hasta nuevo aviso. La v0 (claroscuro sobre negro) se usó en el piloto PAL-2026-001. Propuesta y referencias: `docs/estilo_v2/propuesta.md`.

## Paleta
| Uso | Color | HEX |
|---|---|---|
| Fondo (papel) | Papel claro con grano | `#EFE7D6` |
| Trazo, texto | Tinta ferrogálica | `#2B2A33` |
| Personaje, superficies | Pergamino | `#ECE1C8` |
| Acento único (palabra clave, revelaciones, grados) | Rojo cinabrio | `#9E2B25` |
| Momentos de revelación | Negro profundo (claroscuro de la v0) | `#0B0B0D` |

## Tipografía
Títulos y carteles en serif (Cormorant Garamond, OFL, en `canales/palimpsesto/fuentes/`). Subtítulos dinámicos en Inter Black en mayúsculas, con contorno de tinta. Rótulos y créditos en Inter.

## Elementos
- **El Cronista** (`scripts/personaje.py`): cabeza redonda color pergamino con trazo de tinta, ojos de punto, cejas expresivas, abrigo gris tinta y bufanda cinabrio. Puede llevar accesorios de época (capucha, chistera…). Es el narrador visible: señala, reacciona y duda. Diseño propio: no copia personajes de otros canales.
- **Formas unidas** (pedido del Director, 27-dic-2026): cada personaje o animal es una sola silueta con contorno continuo; dentro, solo líneas finas. No se dejan ver las figuras geométricas de construcción (`unir`, `curva` y `miembro` en `scripts/personaje.py`).
- **Personajes históricos:** caricaturas evidentes con la misma lógica de trazo, identificadas con un cartel de nombre. Nunca un rostro fotorrealista inventado de una persona real.
- **Material real:** documentos, obras y mapas "pegados" sobre el papel con cinta, con sombra suave y un zoom lento. Llevan siempre su crédito y su licencia en pantalla.
- **Subtítulos dinámicos:** 2–3 palabras a la vez, centrados abajo, con la palabra clave en cinabrio y sincronizados con la voz.
- **Carteles:** lugar, fecha y concepto en serif, sobre una cartela de pergamino.
- **Grados de evidencia en pantalla:** ● H · ◐ I · ○ Hp · ✕ L.
- **Firma visual:** la transición "palimpsesto" (un texto superior se desvanece y deja ver el inferior) entre actos y en las revelaciones.

## Imágenes que no existen
Se diseñan en este orden: 1) dibujo por código (escenas, objetos, mapas esquemáticos, el personaje); 2) ilustración IA con un bloque de estilo fijo (trazo de tinta, colores planos de la paleta, sin texto), solo con facturación y presupuesto verificado. Rótulo **ANIMACIÓN** (pequeño, esquina inferior izquierda) en todo diseño propio; aviso al inicio del vídeo: "Las escenas animadas son ilustraciones".

## Miniaturas
El Cronista o un personaje en caricatura + un objeto real reconocible + 2–4 palabras en serif grueso (una en cinabrio). Fondo de papel o claroscuro. Sin flechas, círculos rojos ni caras de pánico. Lo que muestra la miniatura aparece en el vídeo.

## Voz del narrador
Chatterbox multilingüe "sobria" (MIT): `exaggeration=0.4`, `cfg_weight=0.5`, semilla fija, `language_id='es'`. Postproceso: `highpass=f=70, acompressor=threshold=-18dB:ratio=2.5, loudnorm=I=-16:TP=-1.5`, 44,1 kHz. Alternativa: Kokoro `em_alex` (v0).
