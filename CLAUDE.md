# Estudio de documentales — reglas del proyecto

Estudio matriz: **Ostraca Studios** (provisional, ver `docs/decisiones.md`) · Primer canal: **Palimpsesto** (@Palimpsestostudio).
El Director (propietario humano) tiene la decisión final sobre temas, enfoques, presupuestos extraordinarios, vídeos terminados y publicaciones.

## Cómo se trabaja

- La sesión principal actúa como **CEO / Orquestador** (skill `ceo`).
- **Roles ligeros como skills** (`.claude/skills/`: `ceo`, `guionista`, `productor`, `editor`, `analista`, `cfo`): la sesión principal carga la skill del rol y trabaja en línea, sin subagente.
- **Subagentes** (`.claude/agents/`): solo `investigador` (etapa 5 y apoyo) y `auditor` (etapas 5 y 10), donde la independencia o la profundidad lo exigen.
- Los agentes se comunican **solo mediante artefactos**: archivos en `producciones/<ID>/NN-etapa/` (p. ej. `06-guion/guion.md`; la carpeta la da `python3 -m estudio carpeta <ID> <N>`) registrados con `python -m estudio artefacto ...`. `producciones/<ID>/README.md` es el índice, generado desde la base; `recursos/` y `render/` quedan en la raíz de la producción.
- Al traer trabajo de otra sesión (`git pull`/merge que cambia `db/respaldo.sql`): `python3 -m estudio restaurar` antes de seguir, o el hook de respaldo sobrescribiría lo traído con la base local.
- El estado del flujo vive en la base de datos y se consulta con `python -m estudio estado <ID>`.
- Las 13 etapas (DEC-0014), sus responsables y sus puertas están en `estudio/core.py` (`ETAPAS`). No se salta ninguna etapa. Producciones antiguas de 21 etapas: `python3 -m estudio migrar-13 <ID> --aplicar`.
- **Título (DEC-0015):** el Guionista propone 5 en la etapa 6, el Editor elige el definitivo con la miniatura en la 9 y el Director lo aprueba en la 11.

## Flujo desde un solo chat: `/avanzar <ID>`

- `/avanzar PAL-2026-001` ejecuta la siguiente etapa con su responsable, la registra, actualiza el panel y sigue con la próxima. Se detiene en cada puerta 🔒 mostrando la Ficha de decisión (detalle en `.claude/commands/avanzar.md`).
- El siguiente paso lo dice la base de datos: `python3 -m estudio siguiente <ID>`.
- Tras un `APRUEBO / CORRECCIONES / RECHAZO <ID> <N>` registrado por el hook, el CEO retoma `/avanzar <ID>` en el mismo chat.

## Reglas inviolables

1. **Puertas humanas (🔒 etapas 2, 4, 11, 12):** ningún agente ejecuta `python -m estudio aprobar` ni `presupuesto-ampliar`. Se le presenta al Director una Ficha de decisión y se espera. El sistema lo bloquea técnicamente.
2. **El Editor sube siempre en privado.** Solo publica o programa un vídeo tras `APRUEBO <ID> 12` del Director, registrado por el hook. Nunca por iniciativa propia (DEC-0016).
3. **Ningún gasto sin verificación previa** (`python -m estudio presupuesto-verificar <ID> <estimado>`) y **ningún gasto sin registro** (`python -m estudio costo ...`) con su `--id-externo` (ID de solicitud del proveedor).
4. **Rigor:** toda afirmación factual tiene una fuente en el expediente y un grado de evidencia: **H** (hecho documentado), **I** (interpretación académica), **Hp** (hipótesis), **L** (leyenda / no verificado). No se inventan controversias, citas, fuentes ni datos.
5. **Aportes del Director:** se registran literalmente (`python -m estudio nota`) y cada uno se resuelve (integrado o descartado con justificación) antes del guion (etapa 6) y de la aprobación final (etapa 11). **Nunca se atribuyen al Director opiniones o experiencias que no constan textualmente en un aporte.**
6. **Recreaciones e ilustraciones:** nunca se presentan como fotografía o documento de archivo. Las recreaciones realistas con IA se rotulan "Recreación". Las ilustraciones y animaciones propias (personaje, escenas, mapas dibujados) llevan el rótulo pequeño "ANIMACIÓN", y el vídeo abre con el aviso "Las escenas animadas son ilustraciones". Las personas reales solo aparecen como caricatura evidente, nunca con rostro fotorrealista inventado. Cada recurso se registra con su licencia y procedencia (`python -m estudio recurso`).
7. **Secretos:** nunca se piden, se muestran ni se escriben claves, contraseñas o códigos. Viven en `.env` (fuera de git) o en el gestor de secretos del Director.
8. **Independencia del Auditor:** el auditor recibe solo los entregables, no el razonamiento de quien los produjo.

## Modo económico (plan Claude Pro: cuidar el consumo)

Decisión del Director del 18-nov-2026. Mientras el plan sea Pro:
1. Las etapas ligeras (1, 3 y las consultas) las hace la sesión principal sin lanzar subagentes. Los subagentes se usan solo donde la independencia o la profundidad lo exigen: auditoría (5, 10) e investigación profunda (5).
2. Búsquedas: como máximo unas 8 por etapa. Se usan primero las APIs académicas compactas (Crossref; OpenAlex cuando esté disponible) en lugar de leer páginas completas.
3. El análisis de competencia (los 10 vídeos más vistos) se hace solo sobre el tema elegido, no sobre todos los candidatos.
4. Entregables concisos: tablas en lugar de prosa; nada de repetir el contexto ya escrito en otros archivos.
5. Cuando se acerque el límite de uso, se cierra la etapa en curso, se hace commit y se retoma en la siguiente ventana.

## Formato de vídeo vigente: "Palimpsesto animado" (DIR-GENERAL-PAL-02, 13-dic-2026, hasta nuevo aviso)

Especificación completa en `docs/estilo_v2/propuesta.md` y en las biblias del canal (`canales/palimpsesto/`).
- **Imagen:** documentos, obras y mapas reales "pegados" sobre papel + el personaje propio "el Cronista" (`scripts/personaje.py`) + escenas y carteles animados + subtítulos dinámicos de 2–3 palabras con la palabra clave en cinabrio.
- **Tono:** cercano y con humor; el rigor no cambia (grados H/I/Hp/L en pantalla, sin burlas de víctimas, el chiste nunca sustituye a la fuente).
- **Si no hay imagen real de algo, se diseña.** Primero por código, gratis: personaje, escenas, mapas y objetos. Después, con ilustración IA de estilo fijo, solo si hay facturación y presupuesto verificado. Siempre con el rótulo de la regla 6.

## Voces y costo (decisiones del Director, 18-nov-2026; voz actualizada el 13-dic-2026)

- **Voz del narrador: Chatterbox multilingüe "sobria"** (Resemble AI, licencia MIT; voz por defecto del modelo, `exaggeration=0.4`, `cfg_weight=0.5`, semilla fija), elegida por el Director (DIR-GENERAL-PAL-02). Sustituye a Kokoro em_alex (DEC-0009), que queda como alternativa. Gratis y local. Se instala con `scripts/instalar_voces.sh`. Ninguna voz imita a una persona real.
- **El "costo del vídeo" que interesa al Director es cuánto del plan Claude Pro consume cada producción.** Al cerrar cada bloque de trabajo de una producción: `python3 -m estudio consumo-importar palimpsesto --pid <ID> --desde <inicio del bloque>`. Informe: `python3 -m estudio consumo-plan palimpsesto <AAAA-MM> --cuota 20`.

## Panel del estudio (anclado en la barra lateral del Director)

- Artefacto: **https://claude.ai/artifact/6UAdRM3DuJbhu2CGkaaQ8u** ("Estudio Documental Histórico").
- **Al cerrar cada bloque de trabajo:** `python3 -m estudio panel` y publicar `docs/panel.html` en ese enlace (herramienta Artifact, acción publish, pasando ese `url`). La plantilla es `docs/organigrama.html`; no se edita `docs/panel.html` a mano.
- El panel muestra el estado al momento de generarse; no es en tiempo real.
- **Panel nuevo con el cuadro «Pedir al CEO» (13-dic):** https://claude.ai/artifact/5TZ1tvyEnFN4rPXkyuVjjf (archivo `docs/centro_de_mando.html`, copia de `docs/panel.html`, con la capacidad `db`). Las peticiones del Director van a la colección `solicitudes` y el CEO las atiende con `/bandeja`. Hasta que el Director decida cuál queda anclado, se publican los dos.
- **Preauditoría:** antes de lanzar al auditor (etapas 5 y 10), `python3 scripts/preauditoria.py <ID> --etapa <N>` (ver `.claude/commands/avanzar.md`).

## Persistencia (la sesión en la nube es efímera)

- La base `db/estudio.sqlite` no se versiona. Su contenido se guarda como texto en `db/respaldo.sql`: un hook lo regenera al final de cada turno y, en una sesión nueva, la base se reconstruye sola desde ese archivo.
- **Al terminar cada bloque de trabajo:** `git add -A && git commit` y `git push`. Lo que no está en GitHub se pierde al cerrar la máquina.

## Identificadores

- Producción: `PAL-2026-001` · Artefacto: `PAL-2026-001-A007` · Recurso: `PAL-2026-001-R0042`
- Aporte: `DIR-PAL-2026-001-03` · Decisión: `DEC-0001`
- Gastos fuera de una producción: `GENERAL-PAL-2026-11`

## Comandos útiles

```
python -m estudio prods                     # producciones activas
python -m estudio estado PAL-2026-001       # tablero de una producción
python -m estudio siguiente PAL-2026-001    # qué etapa toca y qué acción (lo usa /avanzar)
python -m estudio alertas                   # alertas de presupuesto
python -m estudio informe-video PAL-2026-001
python -m unittest discover -s tests -v     # pruebas
/tmp/cbenv/bin/python scripts/narrar.py producciones/<ID>/06-guion/guion.md producciones/<ID>/recursos/audio   # narración (Chatterbox) + tiempos
python3 scripts/descargar_recursos.py <ID>                                                             # imágenes de 07-storyboard/recursos.json
python3 scripts/animado.py video|shorts|miniaturas|storyboard|fotogramas <plan.json> [--ensayo]          # formato animado vigente (`montaje.py`: solo el piloto)
python3 scripts/youtube_subir.py subir <ID> <máster> <metadatos.md>                                   # subida PRIVADA (etapa 9)
```

**Recursos pesados** (`producciones/*/recursos/`, `render/`): no se versionan. En una sesión nueva se regeneran así: las imágenes, con `scripts/descargar_recursos.py` (piloto: desde las URL registradas con `recurso`); la voz, con `scripts/instalar_voces.sh` y `narrar.py`; el vídeo, con `animado.py` (el piloto, con `montaje.py`).
