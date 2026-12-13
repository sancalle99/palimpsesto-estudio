# Lecciones · PAL-2026-001 (piloto) · etapa 13

**CEO · 19-nov-2026**

| # | Qué pasó | Qué cambiamos |
|---|---|---|
| 1 | La auditoría v1 encontró 3 mayores: un CTA que prometía más de lo que daba la descripción, Shorts que no se entendían solos y un 55 % de tarjetas fijas | Guionista (etapa 6): cada promesa del CTA tiene que estar cumplida en un entregable. Cada Short lleva texto propio con su frase de entrada. Storyboard: ninguna tarjeta fija más de 8 s y al menos una imagen o un diagrama cada 15 s |
| 2 | Corregir costó un re-render completo y un segundo ciclo de auditoría | Antes de llamar al Auditor, el CEO pasa comprobaciones automáticas: subtítulos, duraciones, volumen, rótulos y marcadores "pendiente" |
| 3 | Un solo vídeo consumió el 84 % de la cuota del plan | La mayor parte fue construir herramientas que ya existen: montaje, Shorts verticales, miniaturas, diagramas y subida. El próximo vídeo las reutiliza |
| 4 | YouTube (canal nuevo): no deja subir subtítulos y el campo "contenido alterado" no aparece | Paquete de subida manual sin SRT. Revisarlo cuando el canal tenga antigüedad |
| 5 | Sin API de YouTube, la publicación fue manual | Fase 7: credenciales en `.env`, nunca en el chat |
| 6 | El diagrama del *Stomachion* necesitó una fuente geométrica verificable | Todo gráfico propio con datos lleva su fuente y una prueba automática |

**Pendiente del estudio:**
- Ortografía de la marca (Astraka u Ostraka).
- Puntos ◌ del expediente.
- Fase 7 (API de YouTube y Analytics).
- Biblioteca de animaciones (decisión del CFO).
- Auditor más rápido: hecho el 13-dic (preauditoría automática, `scripts/preauditoria.py`).
