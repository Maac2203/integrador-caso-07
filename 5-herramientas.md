# Misión 5. Las herramientas — Bunker Gym (Caso 07)

## Comparación de opciones (Matriz de decisión)

Escala de calificación en cada criterio: **1 a 5** (multiplicada por el peso correspondiente).

| Criterio | Peso | Opción A: Python + GitHub Actions | Opción B: Make | Opción C: Zapier |
|---|---|---|---|---|
| Cumple la restricción del caso | 3 | 5 (15) | 4 (12) | 2 (6) |
| Corre en la nube, sin mi computadora encendida | 3 | 5 (15) | 5 (15) | 5 (15) |
| Tiene el disparador que necesito (correo, archivo, hora…) | 3 | 4 (12) | 4 (12) | 3 (9) |
| La sabemos usar o aprender en el tiempo del proyecto | 2 | 4 (8) | 4 (8) | 4 (8) |
| Es gratis o su versión de prueba alcanza | 1 | 5 (5) | 3 (3) | 1 (1) |
| Se puede exportar y guardar en el repositorio | 1 | 5 (5) | 4 (4) | 1 (1) |
| Manejo claro de pagos parciales, fechas y lógica en Python | 2 | 5 (10) | 3 (6) | 2 (4) |
| **Total ponderado** | — | **76** | **64** | **44** |

## Ficha del stack

*(Reemplaza la versión de Python por la versión exacta que arroje `python --version` en tu consola).*

| Pieza | Tipo | Versión exacta | Qué hace en mi proyecto | Qué otra opción descarté y por qué |
|---|---|---|---|---|
| Python | lenguaje de programación | 3.12.x *(consultar en terminal)* | Procesa socios, pagos parciales, recordatorios (-3, 0, +3 días), suspensión a los 10 días y reporte | JavaScript / Google Apps Script: el docente pidió trabajar con puro Python |
| GitHub Actions | servicio o API | Cloud Runner *(consultar en workflow)* | Dispara el flujo automáticamente en la nube sin tener nuestra PC encendida | n8n local: no corre en la nube para la prueba de funcionamiento |
| CSV | formato de datos | UTF-8 CSV *(consultar en archivo)* | Guarda socios, pagos parciales y reporte en el repositorio | SQLite local sin commit: se perdería al terminar la ejecución en el runner |

## Decisiones de diseño

| Decisión | Opciones | Elegimos | Consecuencia |
|---|---|---|---|
| Plataforma de ejecución | Python + GitHub Actions, Make, Zapier | Python + GitHub Actions | Centraliza todo en puro Python y en el mismo repositorio; la ejecución programada puede retrasarse en horas de alta carga |
| Persistencia de datos | CSV en repositorio con commit, estado en memoria | CSV en repositorio con commit | Conserva saldos de pagos parciales y cambios entre ejecuciones con historial en GitHub, requiriendo evitar escrituras simultáneas |
| Regla de pagos parciales | Descontar abono y marcar `Pagado` solo si saldo == 0; dar por pagado con el primer abono | Descontar abono y marcar `Pagado` solo si saldo == 0 | Mantiene el saldo pendiente real y permite suspender a los 10 días si no se cubrió el total |
```[cite: 1, 19, 20, 21, 22]

Sube `5-herramientas.md` y avísame cuando quede para pasarte de una vez el **código en Python**, el **workflow de GitHub Actions**, **`6-flujo.md`** y **`7-calidad.md`**[cite: 1, 22, 23].
