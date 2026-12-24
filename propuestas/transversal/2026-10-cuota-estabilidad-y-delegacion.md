# Cuota de Claude, estabilidad del equipo y delegación a Antigravity — bloque para FinOps-Ecosistema

> Archivo **sin confirmar**, dejado por una sesión de Claude ajena a las sesiones de
> proyecto (2026-10-10), igual que `REVISION-externa-2026-09-29.md`. La sesión de
> FinOps-Ecosistema lo lleva a su rama y a un PR si Andres lo aprueba. Sin veredicto
> del guardián todavía.
>
> Alcance de la lectura: `CLAUDE.md`, `ESTADO.md`, agentes y documentos de modelo por
> rol de FinOps-Ecosistema, Claude-Proyectos y SeguridadGeneral. **No se leyó
> `~/.claude/`** (carpeta protegida): configuración de usuario, agentes globales,
> hooks instalados y servidores MCP quedan sin auditar.

Eres la sesión de FinOps-Ecosistema dedicada a bajar el consumo de cuota de Claude
por unidad de trabajo y a evitar cortes del equipo, sin tocar seguridad ni calidad.
Las decisiones A, B y C de `~/SeguridadGeneral/04-claude-code/modelos-por-rol-v2/HISTORIAL.md`
no se rediscuten: este bloque ataca lo que esas decisiones no cubren.

Lee primero: `CLAUDE.md`, `ESTADO.md`, `mediciones/claude/2026-09-linea-base.md`,
`docs/03-guardarrailes.md` y
`~/Claude-Proyectos/coordinacion/agendamiento-minimo/00-GUIA-ciclo-antigravity-claude.md`.

## Hallazgos que motivan el bloque

1. **El modelo por rol ya está aplicado y no alcanzó.** Con la v1 vigente, la serie
   marca 84 % semanal a 2 d 18 h de renovar (29/09, seis sesiones en paralelo); Andres
   reporta ~50 % en dos días en la semana del 08/10. La palanca que queda no es el
   modelo de los subagentes.
2. **Sesiones principales de larga vida.** El 29/09 seguían activas sesiones creadas
   entre el 19/08 y el 27/09. Ningún `CLAUDE.md` ni el estándar fijan cuándo cerrar
   una sesión; solo regulan que `CLAUDE.md` sea estable. Cada turno de una sesión
   larga relee su contexto, y cada `/model` dentro de ella lo relee sin caché.
3. **La serie de medición se cortó.** Dos lecturas (29 y 30/09) de una serie que debía
   ser diaria, sin desglose por modelo ni por sesión. No se puede decir qué sesión
   gasta la cuota.
4. **Agentes en Opus que no son compuerta.** En FinOps-Ecosistema cinco de seis
   agentes están en `opus`; `devsecops` y `proyectos` lo están en todos los
   repositorios, con descripción «usar proactivamente». Por el criterio de
   `README.md` §2.2 (quién verifica la salida), la salida de `devsecops` la verifican
   `actionlint`, el CI y `seguridad`; la de `proyectos` es un informe.
5. **El ciclo Antigravity ↔ Claude ya existe, pero manual.** Andres pega los prompts
   entre ambas herramientas. Roles y regla de oro ya están decididos.
6. **El corte del 10/10 (02:39–02:45) fue memoria local**, no cuota: Playwright
   (`chrome-headless`), `next-server`, Chrome y la app de escritorio agotaron 32 GB y
   swap; el kernel mató GNOME Shell y con él la sesión.
7. **Worktrees acumulados:** 20 en `FinOps-Ecosistema/.claude/worktrees/`. Están en
   `.gitignore`, así que no inflan las búsquedas; son riesgo de avance sin fusionar
   y ocupan disco.

## Las decisiones que no se tocan

1. `revisor-codigo`, `code-reviewer`, `seguridad`, `seguridad-cumplimiento`,
   `planificador`, `guardian-*` y `analista-*` siguen en `opus` (decisión C).
2. La configuración de usuario (`~/.claude/settings.json`) la fija una persona.
3. Ningún dato de cliente regulado, secreto, ni código de autenticación, IAM, pagos o
   firma sale hacia Gemini. Repositorios excluidos por defecto: los de carácter regulado (lista en la sesión dueña) y todo lo productivo de SeguroLoTengo.
4. Claude no corrige lo que Antigravity construyó; Antigravity no discute el veredicto.
5. Ningún worktree se borra sin comprobar antes que su rama está fusionada o vacía.

## Qué construir, por bloques

### Bloque 0 — Estabilidad del equipo (1 h; requiere a Andres una vez)
- Envoltorio `scripts/local/con-limite.sh` que lance cualquier comando pesado con
  `systemd-run --user --scope -p MemoryMax=<N>G -p MemorySwapMax=0`. Entregar a las
  sesiones dueñas de `c2-cap.sh` y `cap-c3.sh` el cambio para usarlo, para correr
  capturas contra `next build && next start` y no `next dev`, y Playwright con un
  solo *worker*.
- `earlyoom` con `--prefer 'chrome-headless|next-server'` y
  `--avoid 'gnome-shell|claude'`. **Requiere a Andres:** una instalación con `sudo`.
- Sesiones largas de la CLI dentro de `tmux`.
- **Prueba:** repetir la captura que provocó el corte con el límite puesto; debe
  morir el script y no la sesión gráfica. **Costo:** cero cuota.

### Bloque 1 — Medición por sesión y por modelo (2 h)
- Retomar la serie diaria de `get_usage` y agregar, por jornada, las sesiones
  abiertas, su modelo y su fecha de creación (`get_session`, metadatos).
- **Decisión de Andres:** permitir o no leer de `~/.claude/projects` únicamente los
  contadores de tokens por modelo (campo `usage`), nunca el contenido. Hoy la regla
  lo excluye entero; sin eso no hay desglose por sesión.
- **Prueba:** una semana con el dato de qué tres sesiones concentran el consumo.

### Bloque 2 — Ciclo de vida de sesiones (1 h; cambio de norma, por PR en SeguridadGeneral)
- Proponer a SeguridadGeneral una regla nueva en `04-claude-code/README.md` §2.4 y en
  `CLAUDE.md.template`: una sesión por bloque de trabajo; al cerrar el bloque,
  `ESTADO.md` actualizado y sesión nueva; no alternar `/model` dentro de una sesión;
  las tres sesiones coordinadoras se abren a demanda y leen `ESTADO.md` e
  `informes/`, no conversan entre sí en vivo.
- Tope de sesiones principales simultáneas (propuesta: tres) mientras la cuota sea
  la restricción.
- **Prueba de no regresión:** ningún avance fuera de `ESTADO.md` o de un PR al
  cerrar una sesión; se verifica reabriendo desde cero.

### Bloque 3 — Agentes que no son compuerta (30 min; decisión de Andres)
- Simular `devsecops` y `proyectos` en `sonnet` con las dos salvaguardas ya escritas
  para la excepción del revisor (pasa además por `seguridad` en `opus` todo lo que
  toque IAM, autenticación, dependencias, infraestructura, pagos, firma o datos
  personales; manifiesto de reversión listo).
- Quitar «usar proactivamente» de los agentes en `opus` cuya invocación automática
  no sea una compuerta.

### Bloque 4 — Servidor MCP propio de delegación a Antigravity (4–6 h)
Servidor *stdio* mínimo y auditable (Python con FastMCP), en repositorio propio con
el estándar DevSecOps; no se instala ningún puente de terceros con `npx -y`.
- Herramientas: `delegar_tarea` (repositorio, instrucción, rutas permitidas, criterio
  de terminado, tiempo máximo), `analizar_archivos` (solo lectura, devuelve resumen)
  y `estado_tarea`.
- Cada tarea corre en un worktree y rama propios, dentro de `con-limite.sh`, con
  tiempo máximo y sin terminal interactiva.
- **Devuelve a Claude solo:** resumen corto, `git diff --stat`, código de salida de
  las pruebas y ruta del registro. Claude revisa el *diff*, nunca relee la salida
  completa: de eso depende el ahorro.
- Lista de exclusión de repositorios y rutas (decisión 3) aplicada en el servidor y
  probada negando.
- Registro local de cada delegación (tarea, modelo, duración, resultado) para medir.
- **(verificar) en la máquina:** modo no interactivo y selección de modelo de `agy`
  (`agy --help`); la cuota de Antigravity es una sola para aplicación, CLI y SDK, y
  el agente no ve cuánta le queda.
- **Requiere a Andres:** iniciar sesión de `agy` una vez.
- **Prueba:** una tarea mecánica real (pruebas unitarias de un módulo de un
  repositorio no excluido) delegada, verificada por `revisor-codigo`, con la cuota de
  Claude medida antes y después frente a la misma tarea hecha por `implementador`.

### Lo que NO se construye ahora (y por qué)
- Puentes de terceros (`claude-agy-mcp`, `mcp-delegate-cli`): cadena de suministro
  sin auditar frente a un servidor propio de pocas líneas.
- Bajar revisores o seguridad de `opus`: decisión C vigente.
- Limpieza de worktrees: solo inventario (rama, último commit, fusionada o no) y
  lista para que Andres decida.

## Entregables al cerrar
- Un PR por bloque, con costo en cuota declarado, prueba y reversión.
- `mediciones/claude/` con la serie retomada y el resultado de los bloques 2 a 4.
- `ESTADO.md`; ficha en `~/Claude-Proyectos/proyectos/finops-ecosistema.md` y ficha
  nueva del servidor MCP como módulo reutilizable.
