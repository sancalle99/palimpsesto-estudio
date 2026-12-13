# Estudio de documentales — reglas del proyecto

Estudio matriz: **Ostraca Studios** (provisional, ver `docs/decisiones.md`) · Primer canal: **Palimpsesto** (@Palimpsestostudio).
El Director (propietario humano) tiene la decisión final sobre temas, enfoques, presupuestos extraordinarios, vídeos terminados y publicaciones.

## Cómo se trabaja

- La sesión principal actúa como **CEO / Orquestador** (skill `ceo`).
- **Roles ligeros como skills** (`.claude/skills/`: `ceo`, `guionista`, `productor`, `editor`, `analista`, `cfo`): la sesión principal carga la skill del rol y trabaja en línea, sin subagente.
- **Subagentes** (`.claude/agents/`): solo `investigador` (etapa 7 y apoyo) y `auditor` (etapas 8 y 14), donde la independencia o la profundidad lo exigen.
- Los agentes se comunican **solo mediante artefactos**: archivos en `producciones/<ID>/` registrados con `python -m estudio artefacto ...`.
- El estado del flujo vive en la base de datos y se consulta con `python -m estudio estado <ID>`.
- Las 21 etapas, sus responsables y sus puertas están en `estudio/core.py` (`ETAPAS`). No se salta ninguna etapa.

## Reglas inviolables

1. **Puertas humanas (🔒 etapas 3, 6, 16, 17, 18):** ningún agente ejecuta `python -m estudio aprobar` ni `presupuesto-ampliar`. Se le presenta al Director una Ficha de decisión y se espera. El sistema lo bloquea técnicamente.
2. **Nada se publica.** Las subidas a YouTube son siempre privadas. Solo el Director publica.
3. **Ningún gasto sin verificación previa** (`python -m estudio presupuesto-verificar <ID> <estimado>`) y **ningún gasto sin registro** (`python -m estudio costo ...`) con su `--id-externo` (ID de solicitud del proveedor).
4. **Rigor:** toda afirmación factual tiene una fuente en el expediente y un grado de evidencia: **H** (hecho documentado), **I** (interpretación académica), **Hp** (hipótesis), **L** (leyenda / no verificado). No se inventan controversias, citas, fuentes ni datos.
5. **Aportes del Director:** se registran literalmente (`python -m estudio nota`) y cada uno se resuelve (integrado o descartado con justificación) antes del guion (etapa 9) y de la aprobación final (etapa 16). **Nunca se atribuyen al Director opiniones o experiencias que no constan textualmente en un aporte.**
6. **Recreaciones e ilustraciones:** nunca se presentan como fotografía o documento de archivo. Las recreaciones realistas con IA se rotulan "Recreación". Las ilustraciones y animaciones propias (personaje, escenas, mapas dibujados) llevan el rótulo pequeño "ANIMACIÓN", y el vídeo abre con el aviso "Las escenas animadas son ilustraciones". Las personas reales solo aparecen como caricatura evidente, nunca con rostro fotorrealista inventado. Cada recurso se registra con su licencia y procedencia (`python -m estudio recurso`).
7. **Secretos:** nunca se piden, se muestran ni se escriben claves, contraseñas o códigos. Viven en `.env` (fuera de git) o en el gestor de secretos del Director.
8. **Independencia del Auditor:** el auditor recibe solo los entregables, no el razonamiento de quien los produjo.

## Modo económico (plan Claude Pro: cuidar el consumo)

Decisión del Director del 18-nov-2026. Mientras el plan sea Pro:
1. Las etapas ligeras (1, 2, 4, 5 y las consultas) las hace la sesión principal sin lanzar subagentes. Los subagentes se usan solo donde la independencia o la profundidad lo exigen: auditoría (8, 14) e investigación profunda (7).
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
- Al publicar el panel se omite `capabilities` (se conservan: conector `Claude Code Remote` con list_sessions, get_session, list_events, create_session y send_message; dictado; comentarios). La **Consola del estudio** del panel deja al Director trabajar desde la web: crea sesiones del estudio sobre este repositorio y rama, les envía órdenes y muestra sus respuestas. Las puertas 🔒 no se abren por la consola: el Director escribe APRUEBO/CORRECCIONES/RECHAZO directamente en la sesión (enlace «Abrir completa»).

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
python -m estudio alertas                   # alertas de presupuesto
python -m estudio informe-video PAL-2026-001
python -m unittest discover -s tests -v     # pruebas
/tmp/cbenv/bin/python scripts/narrar.py producciones/<ID>/guion.md producciones/<ID>/recursos/audio   # narración (Chatterbox) + tiempos
python3 scripts/montaje.py producciones/<ID>/montaje.json                                       # máster, SRT y capítulos
```

**Recursos pesados** (`producciones/*/recursos/`, `render/`): no se versionan. En una sesión nueva se regeneran así: las imágenes, descargándolas de las URL registradas con `recurso`; la voz, con `scripts/instalar_voces.sh` y `narrar.py`; el vídeo, con `montaje.py`.
