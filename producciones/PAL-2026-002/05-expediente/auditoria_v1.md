# Auditoría · PAL-2026-002 · Etapa 8 (expediente de fuentes) · v1

**Auditor independiente · 13-dic-2026 · Entregables:** `expediente.md` (A006, v1) y `investigacion.md` (A005) · **Lista:** secciones A, C (parcial) y G.
**Veredicto: CORRECCIONES** (0 bloqueantes · 2 mayores · 9 menores). El expediente es sólido: ninguna fuente inventada, todos los DOI existen, y las citas de Valla coinciden literalmente con Coleman 1922 y con su página.

## Alcance y límites
- Consultas: 8 lecturas directas de fuentes (Hanover: introducción y texto de Coleman; Fordham/Henderson; *Catholic Encyclopedia* "Donation" y "Valla"; SEP "Lorenzo Valla"; Schaff vol. 7), 1 consulta por lotes a Crossref (14 DOI) y 1 a la API de Commons (10 archivos). No se buscó en la web.
- **No se ha verificado directamente:** F8 (Rojas Donat y De Toro 2023, texto completo), F7 (texto), F4 y F5 (Eusebio y Jerónimo: concuerdan con el texto conocido, pero no se abrieron), F22, F23, F31. Las afirmaciones que dependen solo de F8 (AF-016, AF-030, AF-043, parte de AF-015 y AF-042) quedan sin muestrear.
- Muestreo H/I: 35 de unas 58 AF H/I contrastadas, total o parcialmente (más del 60 %).
- Sección G: `python3 -m estudio aportes PAL-2026-002` no devuelve ningún aporte. La única indicación del Director consta literalmente en DEC-0017 («APRUEBO PAL-2026-002 6 perspectiva A con un toque de B»), y el expediente la cita sin añadir nada más. Conforme: no se le atribuye nada que no conste.

## Verificaciones conformes
| AF | Resultado (fuente abierta por el auditor) |
|---|---|
| AF-001, AF-009 | CE: manuscrito más antiguo "Latin 2777", título "Constitutum domini Constantini imperatoris", dos partes (*Confessio* y *donatio*). Coleman da "Lat. 2778" en la p. 6, como indica el expediente |
| AF-002 a AF-008 | Henderson/Fordham: lepra y médicos, "Mount Serapte", triple inmersión, las "four chief seats", palacio, tiara y *strator* ("holding the bridle… the duty of groom"), lino blanco, "city of Rome… western regions", "province of Byzantium", cláusula "third day before the Kalends of April… for the fourth time, and Galligano". Conforme |
| AF-010 | Coleman p. 6: la leyenda existía en Roma "as early as the last of the sixth century". Conforme |
| AF-012 | CE "314-35"; Coleman p. 1 "314-336". La contradicción está bien recogida |
| AF-013, AF-014, AF-015 (Grauert), AF-018, AF-020 | CE: 750–850; Esteban II (Döllinger, Hauck, Friedrich, Böhmer); Pablo I (Scheffer-Boichorst); Adriano I (Langen, Loening); Grauert: Saint-Denis, 840–850; carta de Adriano I de 778. Coleman p. 1: Pseudo-Isidoro "about 847-853". Conforme |
| AF-017 | Introducción de Halsall: 754, 756 y "not as a benefaction but as a restoration". Conforme |
| AF-022 | Coleman p. 2: "no less than ten Popes of whom we know". Conforme |
| AF-029 (marco) | Coleman p. 3: "some seven years earlier… even better than Valla did". CE: Cusa, *De conc. cath.* III, ii, "dictamen apocryphum". La cita latina del expediente no se ha verificado (HAL-01) |
| AF-032, AF-033, AF-035 | Coleman p. 4: títulos *Declamatio / Libellus / Oratio*, 1440, secretario de Alfonso, "may well be considered as part of the campaign". Conforme |
| AF-036 a AF-041 | Coleman, cotejo literal y por página: p. 29 ("contradictions, impossibilities, stupidities, barbarisms and absurdities"), p. 85 (sátrapas), p. 94 (latín) y p. 95 (Constantinopla), p. 107 (*phrygium*), p. 111 (*banna*), p. 116–117 (*udones* y Marcial, "ill-smelling goat"), p. 67 (Eutropio), pp. 69–71 (monedas, "Concordia orbis"), p. 21 ("How they will rage against me"). **Todo conforme, palabra por palabra** |
| AF-039 (nota) | Coleman pp. 6–7 incluye *banda* y *satraps* entre los rasgos de los documentos italianos del siglo VIII (véase HAL-07) |
| AF-034, AF-044, AF-046, AF-047, AF-048, AF-049 | SEP: llegada a la corte de Alfonso en 1435, paz con el papa en 1443, 1447, secretario en 1455, nacimiento "most likely 1406", enterrado en Letrán, tumba retirada en el siglo XVI ("probably between the 1560s and 1580s") cuando sus obras entraron en el Índice. CE (Benigni): nacimiento en 1405, Nápoles en 1433, 1448 con Nicolás V, muerte el 1-ago-1457, canonjía en Letrán concedida por Calixto III. Las contradicciones están bien recogidas |
| AF-050 | Coleman p. 4: Hutten "in 1517". CE: "Mainz, 1518". Conforme con el tratamiento "hacia 1517–1518" |
| AF-053 | Schaff: Lutero conoció el tratado "as republished by Ulrich von Hutten"; carta "to Spalatin, Feb. 23, 1520": "I can hardly doubt… that the Pope is the Antichrist". Conforme con F19 (véase HAL-08) |
| AF-056, AF-057, AF-058 | CE: Baronio, *Annales* ad an. 324; "without doubt a forgery". Coleman p. 5: "that has long been obvious". Conforme |
| Bibliografía | Crossref confirma F6, F7, F8, F12, F13, F14, F15, F16, F17 (ambas versiones), F18, F25, F26 y F28: títulos, autores y años correctos |
| Recursos (Commons) | Las licencias coinciden con la tabla de `investigacion.md` §4: Sailko CC BY 3.0; la foto de Garrisi y el grabado de Valla del Rijksmuseum, CC0; Rafael, Juan de Juanes, Cusa, Cranach, Boissard y De Bry, la portada de la *Declamatio* y el retrato "Reuchlin Hutten Luther", dominio público |

## Hallazgos

**HAL-01 · mayor · AF-029, AF-026 y AF-054 · Citas textuales que no se leyeron en su fuente original y no están marcadas como tales.**
Evidencia: la regla de citas del propio expediente dice "solo se citan textualmente los pasajes leídos en la fuente". (a) AF-029 da con grado H y **sin ◌** la frase latina de Cusa "sunt meo iudicio illa de Constantino apocrypha", tomada de F8, que cita la ed. de Kallen. Ni la ed. de Kallen ni F18 (Sigmund) se han consultado, y la *Catholic Encyclopedia* resume el mismo pasaje con otras palabras ("dictamen apocryphum"). (b) AF-026: el latín del diploma de Otón III viene de F8, n. 61, y está marcado ◌, pero en la columna de fuentes figura como si fuera el texto del diploma. Conviene comprobar las grafías (*mutilus*) en dMGH. (c) AF-054: "significant and too-little-appreciated" sale del resumen de F13, que es lo único que se leyó, y la nota no lo dice.
Corrección: marcar las tres citas como "de segunda mano (F8)" o "del resumen", con ◌, y no ponerlas en pantalla entre comillas hasta leerlas en Kallen o Sigmund (F18), en dMGH (F23) y en el artículo de Whitford (*RQ* 61.1, 2008, 26–52). Si no se leen, presentarlas como paráfrasis atribuida.

**HAL-02 · mayor · `investigacion.md` §5 · Falta el análisis de competencia que exigen CLAUDE.md y la lista B.**
Evidencia: la etapa 1 aplazó el análisis de los 10 vídeos más vistos "al tema elegido", pero en la etapa 7 una sola búsqueda no encontró vídeos en español y la sección termina con "si el CEO lo considera necesario". Existen vídeos divulgativos en español sobre la Donación, así que el resultado indica que la búsqueda no bastó, no que no haya competencia. Sin ese análisis no se puede comprobar en la etapa 14 la lista B ("enfoque distinto al de los vídeos más vistos"). Es honesto (no se inventan visitas), pero está incompleto.
Corrección: antes del guion (etapa 9), buscar directamente en YouTube ("Donación de Constantino", "Lorenzo Valla", "Donation of Constantine"), anotar los 10 vídeos más vistos (título, canal, visitas, fecha, enfoque) y explicar en qué se diferencia el enfoque A+B.

**HAL-03 · menor · AF-021 · Fecha de la carta de León IX.**
Evidencia: el año 1054 descansa solo en la CE de 1909 (F9) y en Wikipedia (F24), y la fuente primaria está marcada ◌. Parte de la bibliografía moderna fecha la carta *In terra pax hominibus* en septiembre de 1053; el auditor no lo ha verificado.
Corrección: confirmar el año en una fuente académica moderna (Fuhrmann, F28, o Fried, F6). Mientras tanto, narrar "a mediados del siglo XI" o "1053–1054".

**HAL-04 · menor · AF-055 · Fuentes débiles para las fechas de la Sala de Constantino.**
Evidencia: el grado H se apoya en F21 (divulgación) y en una ficha de Commons ("1520-24"). Las fechas son correctas en lo esencial, pero ninguna de las dos fuentes es académica.
Corrección: añadir la ficha de los Museos Vaticanos o una monografía sobre la sala, y mantener "c. 1520–1524".

**HAL-05 · menor · AF-004 frente a `investigacion.md` §3 · Fecha de los frescos de San Silvestro.**
Evidencia: AF-004 da "(1246)" sin ◌, mientras que la tabla de contradicciones mantiene abierta la disyuntiva 1246/1247 y propone "mediados del siglo XIII".
Corrección: unificar los dos documentos, con la misma marca ◌ hasta que se confirme en una fuente académica.

**HAL-06 · menor · AF-046 · Formulación incoherente para el guion.**
Evidencia: el expediente propone "hacia 1448" y la investigación (§3) "hacia 1447–1448", con las mismas fuentes (F10: 1448; F11: 1447).
Corrección: elegir una formulación y usarla en los dos documentos.

**HAL-07 · menor · AF-039 (nota) · "y los estudios posteriores confirman".**
Evidencia: Coleman (pp. 6–7) sí incluye *banda* en su lista de rasgos del siglo VIII, pero la expresión "los estudios posteriores confirman" no cita ninguna fuente. Además, el texto de Graciano que usó Valla dice *banna* y Zeumer dice *banda*; conviene no mezclar las dos grafías en pantalla.
Corrección: limitar la nota a Coleman, o citar el estudio posterior (Fried, F6, o Brandes). Explicar la variante *banna/banda*.

**HAL-08 · menor · AF-053 · Fecha y versión de la carta de Lutero.**
Evidencia: Schaff dice literalmente "Feb. 23, 1520". Otras referencias la fechan el 24-feb (el auditor no lo ha verificado). Además, la frase en inglés es una traducción de Schaff de un original latino.
Corrección: dejar "febrero de 1520" (como ya se propone) y, si se cita en pantalla, rotular "trad. de Schaff" o "trad. propia" hasta consultar *WA Br* 2.

**HAL-09 · menor · F12, F25 · Referencias incompletas.**
Evidencia: según Crossref, F12 es G. Cattaneo, *Giornale Italiano di Filologia* 66 (2014), 267–280; el expediente solo dice "Brepols, 2014". La autoría de F25 no consta en Crossref (OpenAlex la atribuye a Bowersock, ◌).
Corrección: completar F12 con la revista, el volumen y las páginas, y no atribuir F25 a nadie mientras no se confirme.

**HAL-10 · menor · C (derechos) · Restricciones ajenas al derecho de autor y textos de Fordham.**
Evidencia: (a) la página de Fordham (F1) advierte: "Unless otherwise indicated the specific electronic form of the document is copyright… No permission is granted for commercial use". La traducción de Henderson (1910) es de dominio público, pero la forma electrónica y la introducción de Halsall no lo son. (b) Los frescos de Santi Quattro Coronati están en Italia: la licencia CC BY 3.0 de la fotografía de Sailko no exime de las posibles restricciones de reproducción comercial del patrimonio cultural italiano (Codice dei beni culturali, arts. 107–108), que Commons suele advertir con una plantilla aparte. (c) Sailko CC BY 3.0 exige atribución con enlace a la licencia.
Corrección: en pantalla, mostrar el texto de Henderson desde un escaneo de 1910, no desde la página de Fordham, y citar a Halsall solo de forma breve y atribuida. En la etapa 12, revisar en cada ficha la advertencia sobre patrimonio cultural italiano y preparar la atribución de Sailko para la descripción.

**HAL-11 · menor · AF-047 · Precaución visual sobre Letrán.**
Evidencia: SEP: "the present memorial is not Valla's tombstone".
Corrección: si se muestra el monumento actual de Letrán, no presentarlo como la tumba de Valla. Añadirlo como nota a AF-047.

## Grados H/I/Hp/L
En general están bien asignados: el contenido del documento está rotulado "H (contenido del texto)"; las tesis de datación y los recuentos de Coleman, como I; los mitos (AF-060 a AF-062), como L; y las precauciones, separadas de los mitos sin inventar que circulen. Las afirmaciones con una sola fuente están rotuladas H◌ y no se narran. No hay controversias inventadas: la de Fried y Gandino está atribuida. Los matices políticos (AF-035) y el de la persecución (AF-064) se apoyan en fuentes verificadas.

## Condiciones para aprobar en la v2
Resolver HAL-01 y HAL-02. Los menores pueden corregirse en la misma v2 o, si el CEO lo justifica, antes de la etapa 9 (HAL-03 a HAL-09) y en la etapa 12 (HAL-10 y HAL-11).
