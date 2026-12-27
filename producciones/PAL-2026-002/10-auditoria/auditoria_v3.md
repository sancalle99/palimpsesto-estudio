# Auditoría · PAL-2026-002 · Etapa 10 · v3 (acotada al cambio de dibujo)

**Auditor independiente · 27-dic-2026** · Base: `preauditoria.md` (0 fallas, 4 avisos) y `correcciones_v3.md`.
**Veredicto: APROBADO** (0 bloqueantes · 0 mayores · 2 menores). Se recomienda corregir HAL-11 antes de la subida: la voz y el dibujo no coinciden.

## Comprobaciones

| Punto | Resultado |
|---|---|
| Cabra (planos 63 y 94, S3, miniatura C) | Cumple: un solo contorno. Barba, cuernos, oreja y cola quedan integrados; no hay piezas sueltas |
| Caballo (plano 19) | Cumple como silueta. Color de la gualdrapa: HAL-11 |
| Personajes (muestra) | Cumple: cabeza, tocado, barba, ropa y brazos unidos. Quedan líneas finas interiores (puño, pliegues), propias del dibujo |
| Texto, sellos, créditos y subtítulos | Nada tapado ni fuera de cuadro en la muestra |
| Rótulos | "ANIMACIÓN" en todos los fotogramas con dibujo del máster y de los Shorts; aviso inicial visible en 0:03 |
| Guion y expediente | Sin contradicciones en la muestra, salvo HAL-11 |
| Shorts S1–S4 | Correctos en la muestra |
| Miniaturas A y C | Correctas y legibles. En A el pergamino sale un poco por la derecha; es decorativo y no corta texto |

## Hallazgos

| ID | Severidad | Dónde | Evidencia | Corrección sugerida |
|---|---|---|---|---|
| HAL-11 | Menor | Plano 19 (1:26–1:31) | La gualdrapa se ve beige, RGB (231, 219, 191), con franja roja, sobre un caballo casi blanco (249, 243, 234). La voz dice "gualdrapas blancas" y AF-007 (H), "lino blanco". `correcciones_v3.md` la da por blanca, y no lo es. Lo blanco parece el caballo | En `scripts/objetos.py` (línea 192), gualdrapa blanca y caballo más oscuro (gris o castaño) para que se distinga. Rehacer el plano 19 y el montaje |
| HAL-12 | Menor | Plano 65 (6:48–6:54) | El perfil de la moneda aún tiene el trazo dentado, con pequeñas grietas, en la frente, bajo la nariz y en la mandíbula. Se nota al ampliar. Es el mismo dibujo en los planos 7 y 66, no vistos | Unir el trazo con juntas redondeadas si se vuelve a montar. No justifica un montaje por sí solo |

## Límites
- Vistos 15 fotogramas del máster, 3 más de los 12 fijados: en los primeros elegidos la cabra aún no había entrado. Tiempos: 0:03, 0:34, 1:03, 1:29, 2:11, 3:55, 5:54, 6:35, 6:37, 6:52, 8:11, 8:20, 10:16, 10:17 y 10:17,6.
- Dos fotogramas por Short, tres en S3. En S2 los dos vistos no tienen personajes, así que sus dibujos no se comprobaron.
- No se vieron los 85 planos con dibujos ni el movimiento. No se revisó el audio ni lo que no cambió: valen la v1 y la v2, incluida la decisión pendiente sobre derechos de HAL-02.
