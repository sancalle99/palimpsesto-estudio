# Auditoría · PAL-2026-002 · Etapa 10 (integral) · v2

**Auditor independiente · 22-dic-2026** · Base: `preauditoria.md` (1 falla, 4 avisos) y `correcciones_v1.md`. Solo se revisan los hallazgos anteriores y lo que tocaron las correcciones.
**Veredicto: APROBADO** (0 bloqueantes · 0 mayores · 3 menores nuevos). Condición sobre HAL-02: el riesgo de derechos debe ir en la Ficha de la etapa 11 y decidirlo el Director.

## Hallazgos de la v1

| ID | Estado | Comprobación |
|---|---|---|
| HAL-01 (mayor) | **Resuelto** | La cita "junto con todos nuestros sátrapas" coincide con el escaneo de Henderson (pasaje de la decisión), con la línea marcada correcta. Comprobado en guion, audio, subtítulos, S2 y plano 55 |
| HAL-02 (mayor) | **Documentado; decisión pendiente del Director** | Foto moderna del Vaticano retirada (9:19–9:30, foto histórica del Rijksmuseum). Releídas la página de los Museos Vaticanos y la ficha ICCD8118677: dicen lo que recoge `recursos.md` (la ficha es de otra pintura y no identifica a la entidad). Miniatura B no se ofrece. No es una opinión jurídica |
| HAL-03 | Resuelto | "Muchos historiadores creen…" en audio y subtítulos |
| HAL-04 | Resuelto | Sello de Interpretación académica (4:35) |
| HAL-05 | Resuelto | Texto y fresco separados; la tiara y las riendas se ven en pantalla |
| HAL-06 | Resuelto | "más adelante"; fichas "Primero" y "Después" en el vídeo y en S1 |
| HAL-07 | Resuelto | Fuente [14]; la página de la edición de 1519 usada anuncia el prefacio de Hutten a León X |

**Ficha 11:** debe exponer los dos casos, Santi Quattro Coronati (propietario no identificado; si fuera del Fondo Edifici di Culto haría falta autorización y pago; alternativa: dibujo propio) y la Sala de Constantino (la norma vaticana se refiere a todas las imágenes de sus bienes; el riesgo baja, no desaparece).

## Hallazgos nuevos

| ID | Severidad | Dónde | Evidencia | Corrección sugerida |
|---|---|---|---|---|
| HAL-08 | Menor | `subtitulos.srt` n.º 74 (3:56) y `S1.srt` n.º 16 (0:29) | Falla ✖ de la preauditoría (solape de 0,96 s). El n.º 74 empieza en 00:03:56,000 y la voz dice "pero" en 3:57,0. En S1 el n.º 16 acaba en 00:00:30,000 y debería acabar cerca de 30,96. Causa: `hms()` de `scripts/montaje.py` (línea 395) redondea a 1000 ms y los convierte en 000 sin sumar el segundo. Los subtítulos quemados en la imagen no están afectados | Corregir `hms()` (redondear a milisegundos antes de separar h, m y s) y regenerar solo los SRT, antes de la subida. No requiere render |
| HAL-09 | Menor | `subtitulos.srt` n.º 128 y 168; SRT de S1–S4 | Falla ✖ de la preauditoría: el n.º 128 dura 0,97 s y el n.º 168 tiene 3 líneas. En los Shorts también hay entradas de 3 líneas y S1 n.º 13 dura 0,99 s | Partir o fusionar al regenerar. No bloquea |
| HAL-10 | Menor | Plano 55 (5:39) | La marca sobre "together with all our satraps" aparece al decirse "sátrapas" y se ve alrededor de medio segundo antes del cambio de plano | Adelantar `en_marcas` a "@junto con" si hay otro render. No justifica uno por sí solo |

## Límites
- El audio se comprobó por transcripción automática (Whisper) en los tramos cambiados, no de oído.
- No se volvió a auditar lo que no cambió (cifras, fuentes, originalidad, políticas, música): vale la v1.
- Subida privada: sigue sin auditar (faltan credenciales, según `metadatos.md`).
