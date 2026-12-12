# Propuesta: estilo v2 "Palimpsesto animado" (12-dic-2026)

Origen: aporte del Director **DIR-GENERAL-PAL-01** (dos vídeos de referencia, imágenes reales y animación, una voz menos robótica). **Pendiente de decisión del Director.**

## 1. Qué muestran las referencias

**Limitación:** YouTube bloquea esta máquina ("confirma que no eres un bot"), así que no pude ver los vídeos, leer su transcripción ni escuchar el audio. El análisis sale de 8 imágenes públicas: la miniatura de cada vídeo y 3 fotogramas automáticos, tomados al 25 %, 50 % y 75 %.

| | A · "Los 10 cuadros más famosos del mundo explicados" (El Testigo) | B · "La Odisea" (El Cronista Irreverente) |
|---|---|---|
| Personajes | Monigotes de cabeza blanca redonda, ojos de punto, cuerpo de línea, accesorios de época (boina, sombrero) | Personajes cartoon a color, muy detallados y siempre iguales (Odiseo con casco y capa) |
| Fondos | Escenarios planos y simples (parque, taller) | Ilustraciones completas y saturadas (playa, palacio, isla) |
| Material real | **Sí**: obras originales sobre fondo de papel arrugado | No se ve en los fotogramas |
| Texto en pantalla | Subtítulos de 2–3 palabras en mayúsculas gruesas, con la palabra clave en color | Carteles de lugar o concepto ("ÍTACA", "INMORTALIDAD") |
| Tono (por los títulos y las escenas) | Divulgativo con humor | Irreverente ("absurdo y brutal") |
| Miniatura | Personaje + objetos reales + 2 palabras grandes en amarillo y blanco | Personaje protagonista + título en cartela |

Lo más probable es que las ilustraciones de B estén hechas con IA. **No está confirmado.**

## 2. Qué proponemos

**Base: el estilo A, con personaje propio y documentos reales.** Es lo que pidió (imágenes reales + animación), cuesta 0 USD y lo podemos producir ya. Del estilo B tomamos solo los carteles de lugar y, más adelante, escenas ilustradas en momentos clave si se activa la facturación.

| Elemento | Cómo se hace | Costo |
|---|---|---|
| Personaje "el Cronista" (diseño propio: cabeza pergamino, bufanda cinabrio) | Dibujado por código (`scripts/personaje.py`): poses, parpadeo, boca al hablar, sombreros de época | 0 USD |
| Documentos, cuadros y mapas reales | Archivo con licencia abierta, "pegados" sobre papel con cinta, con zoom suave | 0 USD |
| Subtítulos dinámicos | 2–3 palabras a la vez, palabra clave en cinabrio, sincronizados con la voz | 0 USD |
| Carteles de lugar y fecha | Cartelas tipográficas animadas | 0 USD |
| Escenas ilustradas (opcional, estilo B) | Imágenes IA de un estilo fijo; unas 20–40 por vídeo ≈ 1,5–3 USD | Requiere facturación en Google |

Prueba de concepto (7 s, sin voz): `docs/estilo_v2/prototipo.mp4` y `prototipo_fotograma.jpg`.

**Originalidad:** no copiamos personajes, colores ni recursos visuales concretos de esos canales. YouTube no monetiza el contenido que imita o reutiliza el de otros, y nuestro valor diferencial es el rigor con fuentes reales.

## 3. Decisiones que cambian reglas vigentes

| # | Tema | Hoy | Propuesta |
|---|---|---|---|
| 1 | Tono (biblia editorial) | "Sobrio, suspenso contenido" | Humor y cercanía. **El rigor no cambia:** se mantienen los grados H/I/Hp/L, no hay burlas de víctimas y el chiste nunca sustituye a la fuente |
| 2 | Rótulo de las escenas (regla 6) | "Recreación" en toda recreación con IA | En las escenas dibujadas (caricaturas evidentes), un aviso al inicio ("Las escenas animadas son ilustraciones") y el rótulo pequeño **ANIMACIÓN**. "Recreación" queda para las imágenes realistas |
| 3 | Biblia visual | Fondo oscuro, claroscuro | Fondo de papel claro, tinta y cinabrio; el claroscuro se reserva para los momentos de revelación |
| 4 | Voz | Kokoro em_alex (DEC-0009) | Ver la sección 4 |

## 4. Voz

No pude analizar la voz de las referencias (YouTube bloqueó el audio). **Regla vigente: ninguna voz imita a una persona real**, así que no se clonará la voz del narrador de esos canales.

Muestras del mismo párrafo en `docs/estilo_v2/voces/`:

| Archivo | Motor | Licencia | Comentario |
|---|---|---|---|
| `kokoro_actual_em_alex.wav` | Kokoro (la voz actual) | Apache-2.0 | La que suena robótica |
| `kokoro_em_santa.wav` | Kokoro, otra voz masculina | Apache-2.0 | Mismo motor; cambia el timbre, no la naturalidad |
| `chatterbox_sobria.wav` / `chatterbox_expresiva.wav` | Chatterbox multilingüe (Resemble AI), voz por defecto | MIT (uso comercial permitido) | Más natural y con control de expresividad; bastante más lento en esta máquina |

Medición objetiva de las muestras (mismo texto de 49 palabras, analizado con librosa):

| Muestra | Tono medio | Variación de entonación | Ritmo |
|---|---|---|---|
| Kokoro em_alex (actual) | 129 Hz | 8,5 semitonos | ≈ 191 palabras/min |
| Kokoro em_santa | 139 Hz | 11,2 semitonos | ≈ 194 palabras/min |
| Chatterbox sobria | 121 Hz | 14,4 semitonos | ≈ 238 palabras/min |
| Chatterbox expresiva | 153 Hz | 14,4 semitonos | ≈ 233 palabras/min |

Lo que suena "robótico" es sobre todo la entonación plana: Chatterbox varía un 70 % más que la voz actual. Chatterbox tarda unas 3–5 veces la duración del audio en esta máquina (≈ 30–45 min para 9 min de vídeo). Su ritmo más alto puede deberse a que se salta palabras: hay que comprobarlo escuchando.

**Si quiere que me acerque a la voz de la referencia:** súbame 30–60 s de audio. Mediré el ritmo (palabras por minuto), el tono y las pausas, y elegiré la voz con licencia más parecida, sin clonarla. Otra opción, legítima y con más personalidad: **su propia voz**, grabada o como voz de referencia para Chatterbox con su consentimiento. Eso exige una decisión explícita, porque cambia la regla de las voces.
