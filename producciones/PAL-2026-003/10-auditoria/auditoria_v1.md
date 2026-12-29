# Auditoría integral · PAL-2026-003 · Etapa 10 · v1

## Veredicto: CORRECCIONES
**0 bloqueantes · 5 mayores · 8 menores.** Auditor independiente · 29-dic-2026.

La tesis, las cifras y las fechas se sostienen. Los mayores son tres frases o rótulos que dicen más que la fuente, una promesa que la descripción no cumple y dibujos cortados. Preauditoría: 0 fallas; sus dos avisos (◌) son marcas declaradas de cita indirecta, no hallazgos. El veredicto no se registró en la base.

## Hallazgos mayores

| ID | Ubicación | Evidencia | Corrección sugerida |
|---|---|---|---|
| HAL-01 | 8:14, planos 84 y 85; S1, plano e; textos del S1. Nota X | Es la prueba central. En pantalla: «Todo está desolado», «trad. propia de Akçura (1935) e İnan (1954)». Ambas fuentes dicen «Everything is in **ruin**» (`ak7.txt`, `inan.txt` l. 963). «Everything is desolate» es de *Aramco World* (F10). AF-036 conoce la diferencia, pero el espectador no la ve. Quien defienda el mito puede acusar al canal de alterar la cita | Mantener la voz. Cambiar los pies: «Nota X · trad. propia; "desolado" según Aramco World (1980), "in ruin" en Akçura (1935)». Añadir a la descripción una línea con las dos versiones y [7]. Corregir también los textos del S1 |
| HAL-02 | 3:42, plano 38 | «Es portugués, **copiado de oído** por un turco», con el sello «Hecho documentado». Ni AF-019 ni las fuentes consultadas lo dicen. La nota VI habla de mapas portugueses, es decir, de una copia escrita. Almagià (F3) atribuye los nombres deformados a la lectura del alfabeto latino, al mal estado del original o a un transcriptor. El guion marcaba I y la pantalla muestra H | Regrabar: «Es portugués, escrito en letras árabes» |
| HAL-03 | 2:16, plano 25 (sello H); 10:34, plano 105; alternativa T2 en `metadatos.md` | «Casi nadie enseña [ese texto] en los videos de misterio»: el expediente (§8) reconoce que no se vieron los videos. «Llevaba cinco siglos esperando a que alguien la leyera»: es falso, Kahle y Akçura la publicaron en los años treinta y son fuentes del episodio | Regrabar: «hay un bloque de texto que merece leerse entero» y «Y lleva cinco siglos ahí, para quien quiera leerla». Descartar o reformular T2 |
| HAL-04 | 10:38, plano 106; descripción | La voz y la ficha prometen «el grado de evidencia de **cada** afirmación». Faltan, entre otras: naves de Valencia y tocado de plumas; regalo al sultán en 1517; respuesta de Génova; fecha errónea y opinión de Guedes; monstruos (XXIV); «Ovo sano» (XXII); carta de la Fuerza Aérea; opinión de Hapgood sobre Piri Reis; von Däniken. Tampoco está la fuente de «tres siglos antes de que alguien la viera» (F13) | Completar la lista y añadir F13. Quedan unos 1.500 caracteres. Si no caben, regrabar «de las afirmaciones principales» y cambiar la ficha |
| HAL-05 | Loro, 1:57 (plano 22); barco, S1 a 0:14; serpiente, miniatura A | Dibujos cortados en línea recta por su recuadro: cola del loro, bandera del barco y lengua de la serpiente. Contradice el pedido del Director de siluetas limpias. Los mismos objetos salen en otros planos no vistos (barco: 04, 18, 19, 45, 89; serpiente: 07, 87 y S1) | Ampliar el lienzo de esos objetos en `scripts/objetos.py`, revisar los demás y rehacer planos, Shorts y miniatura A |

## Hallazgos menores

| ID | Ubicación | Evidencia | Corrección sugerida |
|---|---|---|---|
| HAL-06 | Pez, 6:24 y S4; pingüino, 0:34 y miniatura C | Una línea interior curva separa la cola del pez, y otra cada ala del pingüino. Se leen como piezas unidas | Quitar la línea en la unión de cola y alas |
| HAL-07 | 8:27–8:35, planos 86 y 87 | Sello «Interpretación académica» junto a «Observación nuestra». Ningún académico la respalda | Quitar el sello o usar «Hipótesis»; igualar AF-050 y la descripción (◐) |
| HAL-08 | 5:26–5:43, planos 55 y 56 | «No es un error de Piri Reis. Es la equivocación de Colón» suena a hecho. AF-032 es I y no unánime (Almagià la llama hipótesis muy tortuosa). El S3 sí matiza | Regrabar: «Según esta explicación, no es un error de Piri Reis…» |
| HAL-09 | 5:43, plano 57 | Cuba «pegada al continente», con sello H. Almagià (F3) discute que esa costa sea Cuba. El juramento de 1494 sí es H | Sello I en el plano 57 |
| HAL-10 | 6:36, voz y subtítulos | «Esto no lo cuentan los portugueses» va entre comillas, pero la nota y el cartel dicen «los infieles portugueses» | Quitar las comillas del subtítulo o regrabar completo |
| HAL-11 | 8:43, plano 89 | «Tuvieron calor y decidieron no bajar»: la nota dice «se dice que son muy calurosas», no que lo sintieran | «Oyeron hablar de serpientes y calor, y no bajaron». Opcional: el rótulo ya indica I |
| HAL-12 | 4:55, plano 50 | El sello «PERDIDO» tapa «1498» justo cuando la voz da la fecha | Bajar el sello |
| HAL-13 | Derechos; `08-produccion/recursos.md` | Las posibles condiciones de Turquía sobre imágenes de sus museos siguen sin comprobar | Informar al Director en la etapa 11; no exige cambios |

## Lista de control

| Área | Resultado |
|---|---|
| A. Cifras y fechas | Las 15 cifras de la tabla coinciden con las fuentes. Comprobadas además: 10.000 maravedís y corte de lengua, siete palmos, 2 y 22 horas, menos del 1 %, 34 millones de años |
| A. Citas | Notas V, VI, VII, XIV, XXII y XXIV correctas, salvo HAL-10. Nota X: HAL-01 |
| A. Afirmaciones H/I | Más del 20 % contrastado con F1, F2, F3, F4, F8, F9, F10, F11 y F12 |
| B. Originalidad | Cumple. Ausentes del artículo de Wikipedia: plumas y piedra de América en el botín, respuesta de Génova, réplica de Almagià, lectura de Guedes, san Brandán. Enfoque propio: leer las notas |
| C. Derechos | Tres imágenes con licencia y origen registrados. Sin música. Voz sin imitación de personas reales |
| D. Contenido sintético | No declarar es correcto: animación no realista, sin IA generativa de imagen |
| E. Anunciantes | Sin contenido gráfico. Título T5 y miniatura C veraces |
| F. Narrativa | Promesa cumplida en §6; §7 deja abierto lo que no se sabe. Subtítulos: máximo 20,9 caracteres por segundo |
| F. Personajes | Cabeza, ropa y brazos forman una sola silueta en la muestra. Objetos y animales: HAL-05 y HAL-06 |
| G. Director | Dos aportes integrados; no se le atribuye ninguna opinión |

**Políticas de YouTube** (copias almacenadas, leídas el 29-dic-2026): [contenido sintético](https://support.google.com/youtube/answer/14328491?hl=en-au), copia del 21-dic-2026; [monetización y contenido inauténtico](https://support.google.com/youtube/answer/1311392?hl=en), copia del 28-dic-2026. La primera no trae una regla expresa sobre voces sintéticas genéricas.

## Límites
- Vistos 12 fotogramas del máster (0:34, 1:15, 1:32, 1:57, 3:56, 4:07, 4:55, 5:50, 6:24, 7:28, 8:30, 9:12), uno por Short (S1 0:14, S2 0:08, S3 0:24, S4 0:09) y las tres miniaturas. No se vio el resto ni el movimiento.
- No se escuchó el audio: la voz se juzgó por guion y subtítulos.
- Las fichas de Commons y de la Library of Congress no abrieron hoy (429 y 403). Las licencias se juzgaron por el registro.
- La carta de Ohlmeyer, la opinión de Hapgood y el argumento de Heinrich dependen de F4 (◌). F7 y F13 no se releyeron en esta etapa.
