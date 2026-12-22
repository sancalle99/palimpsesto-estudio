# Producción audiovisual — PAL-2026-002

**Etapa 8 · Productor · 22-dic-2026** · Gasto externo: **0 USD**

| Bloque | Resultado |
|---|---|
| Narración | Chatterbox "sobria", unos 10:45. 64 fragmentos del vídeo y 16 de los Shorts, transcritos con Whisper y comparados con el guion (`scripts/verificar_voz.py`) |
| Tomas repetidas | 10 fragmentos con palabras repetidas, inventadas o mal leídas. Semillas en [`tomas.json`](tomas.json); la voz se regenera igual |
| Ritmo | Los fragmentos por encima de 200 palabras/min se frenan (como mucho ×0,86), sin cambiar el tono |
| Imágenes | 15 en el montaje, todas vistas y registradas con licencia y URL ([`recursos.json`](../07-storyboard/recursos.json)) |
| Personajes, objetos y mapas | Dibujados por código, con rótulo ANIMACIÓN |

## Cambios respecto al storyboard

| Plano | Cambio | Motivo |
|---|---|---|
| 12, 20, 21 | Se intercambian dos frescos | Los nombres de archivo estaban cruzados: uno muestra la entrega de la tiara y el otro, las riendas |
| 50 | Alfonso V: retrato de Pisanello, hacia 1449 (The Met, CC0) | Contemporáneo del rey; el de Juan de Juanes no se pudo descargar |
| 51 | Portada identificada: Leiden, 1620 | Pie de imprenta de la propia portada |
| 82 | Índice de la edición de 1519 (Internet Archive) | Nombra el prefacio de Hutten a León X, que es lo que cuenta el guion |
| 84 | Lutero, Cranach, **1521** (Cleveland, CC0) | El de 1520 no se pudo descargar |

| 55 | Página 324 de Henderson en lugar de la 323 | Es el pasaje de la decisión (HAL-01) |
| 87 | Detalle de la foto histórica del Rijksmuseum en lugar de la foto moderna | Condiciones de los Museos Vaticanos (HAL-02) |

## Derechos de los frescos de Santi Quattro Coronati (riesgo abierto)

- **La foto:** CC BY 3.0, acreditada en pantalla y en la descripción.
- **La obra:** las tarifas del [DM 108/2024](https://archiviodistatolaquila.cultura.gov.it/fileadmin/risorse/DOCUMENTI/Allegato_Linee_guida_DM_108_21032024.pdf) se refieren a bienes en custodia del Ministerio de Cultura. El catálogo italiano registra otra pintura de esa misma capilla como en poder de una [entidad religiosa católica](https://sigecweb.beniculturali.it/sigec/item/print/ICCD8118677), así que esa tarifa probablemente no aplica.
- **Lo que falta saber:** si el edificio es del Fondo Edifici di Culto. En ese caso, el vídeo en línea con ánimo de lucro [requiere autorización y pago](https://prefettura.interno.gov.it/sites/default/files/42/2024-09/all2-procedureenuovetariffefec_firmato.pdf). No se encontró quién es el propietario.
- No es una opinión jurídica. La decisión va en la Ficha de la etapa 11.

## Sala de Constantino (Vaticano)

- Los [Museos Vaticanos](https://www.museivaticani.va/content/museivaticani/es/organizza-visita/servizi-per-i-visitatori/immagini-e-diritti.html) exigen autorización escrita para difundir imágenes de sus bienes y limitan las fotos de visitantes al uso privado.
- Por eso se retira la foto moderna (Garrisi, CC0). Los planos 86 y 87 usan solo la foto histórica que el Rijksmuseum publica como CC0. El riesgo baja, pero no desaparece: la norma vaticana habla de todas las imágenes de sus bienes.
