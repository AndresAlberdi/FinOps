# Liquidación de horas y gastos (generador)

Arma, con fecha de corte, una liquidación de horas trabajadas y gastos externos de un proyecto. Solo lectura. Entradas, textos del cliente, montos y salidas van en `datos/liquidacion/` (ignorado por git); aquí no se guarda ninguna cifra ni nombre de cliente. Los scripts solo escriben dentro de `datos/` del repositorio (`salidas.py`); las entregas se copian aparte.

| Script | Qué hace |
|---|---|
| `pr_share.py` | Porcentaje de PR del grupo del proyecto por mes (GitHub, solo lectura); `--congeladas` fija los meses cerrados |
| `horas.py` | Horas por día y rubro desde las marcas de hora de las sesiones |
| `gastos.py` | Gastos por mes desde un registro con fuente y fecha por línea, con la regla de cada proveedor |
| `documento.py` | Documento (HTML a PDF) y hoja «qué cambió», con controles de sumas |

Archivos locales que se necesitan en `datos/liquidacion/`: `grupo-repos.json`, `pr-share-congeladas.json`, `gastos-ledger.csv`, `reglas-gastos.json`, `reuniones-detectadas.csv` (Calendar y enlaces Meet/Teams) y `documento.json` (textos, encabezados, fecha de inicio, tarifa, adelanto, factor y cifras de la versión anterior).

```
L=datos/liquidacion
python3 -I scripts/liquidacion/pr_share.py --desde INICIO --grupo $L/grupo-repos.json --congeladas $L/pr-share-congeladas.json --hasta D --salida $L/pr-share.json
python3 -I scripts/liquidacion/horas.py --desde INICIO --hasta D --shares $L/pr-share.json --salida $L/horas.csv
python3 -I scripts/liquidacion/gastos.py --registro $L/gastos-ledger.csv --reglas $L/reglas-gastos.json --shares $L/pr-share.json --hasta-mes AAAA-MM --salida $L/gastos.csv
python3 -I scripts/liquidacion/documento.py --config $L/documento.json --base BASE.csv --horas $L/horas.csv --reuniones $L/reuniones-detectadas.csv --gastos $L/gastos.csv --hasta D --salida $L/doc.html --cambios $L/cambios.html --csv $L/doc.csv
google-chrome --headless --no-pdf-header-footer --print-to-pdf=SALIDA.pdf file://RUTA/doc.html
```

**Cobertura:** `horas.csv` y `reuniones-detectadas.csv` llevan la columna `corte` (fecha hasta la que se relevó; en las reuniones se anota a mano) y el registro de gastos debe tener todos los meses del período. Si algo no llega a la fecha de corte, `documento.py` falla sin escribir ningún archivo.

**Prueba de reproducción:** con el corte de la versión de referencia, el documento reproduce sus totales de horas.

**Límites:** mide el tiempo entre mensajes, no cada hora trabajada. De las sesiones solo se leen marcas de hora y el nombre de la carpeta, nunca el contenido. Un mes sin porcentaje de PR o sin regla de gasto hace fallar el script a propósito. `pr_share.py` consulta por semanas y falla si GitHub no responde o si una ventana llega a 1000 resultados; los meses cerrados se congelan para que una liquidación enviada no cambie.
