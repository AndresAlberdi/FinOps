# Auditoría de cuota de Claude y plan ajustado

Oct 10, 2026 · @Andres

La auditoría cambia el diagnóstico: el modelo por rol ya está bien aplicado y no es lo que está gastando la cuota. El plan ajustado quedó como bloque para la sesión de FinOps en `FinOps-Ecosistema/propuestas/transversal/2026-10-cuota-estabilidad-y-delegacion.md`, sin commit, igual que la revisión externa del 29/09.

## Límite de la auditoría

`~/.claude` es una carpeta protegida y no se pudo conectar. Se leyó la configuración por proyecto de FinOps-Ecosistema, Claude-Proyectos y SeguridadGeneral. Quedaron sin revisar la configuración de usuario, los agentes globales, los hooks instalados y los servidores MCP.

## Qué encontré

- **Modelo por rol no alcanzó.** Con la v1 ya vigente, la serie propia marcaba 84 % semanal a casi tres días de renovar, con seis sesiones en paralelo.
- **Sesiones de larga vida.** El 29/09 seguían activas sesiones principales creadas entre el 19/08 y el 27/09. Ninguna regla fija cuándo cerrar una sesión; es el principal sospechoso, pero no está medido.
- **La medición se cortó.** La línea base de Claude tiene dos lecturas (29 y 30/09) de una serie que debía ser diaria, sin desglose por sesión ni por modelo.
- **Agentes en Opus que no son compuerta.** `devsecops` y `proyectos` están en Opus con «usar proactivamente». Por el criterio propio (quién verifica la salida) son candidatos a Sonnet.
- **El ciclo con Antigravity ya existe, pero manual.** En «Agenda mínima» Andrés pega los prompts entre ambas herramientas; el MCP automatiza ese relevo con los roles ya decididos.
- **Worktrees acumulados.** Hay 20 en FinOps-Ecosistema. Están en `.gitignore`, así que no inflan búsquedas, pero pueden guardar avance sin fusionar.

## Recomendaciones ajustadas

| Bloque | Qué hace | Cambio respecto a lo anterior |
| --- | --- | --- |
| 0. Estabilidad | Límite de memoria a capturas y Playwright, `earlyoom`, `tmux` | Igual |
| 1. Medición | Retomar la serie diaria y saber qué sesiones gastan | Sube de prioridad |
| 2. Ciclo de vida de sesiones | Una sesión por bloque de trabajo, sin alternar `/model`, coordinadoras a demanda, tope de tres simultáneas | Nuevo; es la palanca principal |
| 3. Agentes | Simular `devsecops` y `proyectos` en Sonnet | Reemplaza «Opus solo para planificar y revisar», que ya se cumple |
| 4. MCP propio a `agy` | Servidor mínimo y auditable; Claude recibe solo resumen, `git diff --stat` y resultado de pruebas | Se mantiene la opción B, con lista de exclusión de repositorios regulados |

Los revisores y `seguridad` siguen en Opus; esa decisión no se tocó.

## Lo que necesito de Andrés

1. **Abrir la sesión de FinOps-Ecosistema** e indicarle que ejecute ese bloque; desde la sesión de auditoría no hay consola en su equipo, solo lectura y escritura de archivos.
2. **Un `sudo`** para instalar `earlyoom`, cuando la sesión se lo pida.
3. **Iniciar sesión en `agy`** una vez, para el bloque 4.
4. **Una decisión:** ¿se permite leer de `~/.claude/projects` solo los contadores de tokens por modelo, nunca el contenido? Hoy la regla excluye esa carpeta entera, y sin eso no hay desglose por sesión.
