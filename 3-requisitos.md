# Misión 3. Requisitos — Bunker Gym (Caso 07)

## Requisitos Funcionales

| ID | Requisito | Se cumple si… | Prioridad |
|---|---|---|---|
| **RF1** | El sistema lee el padrón de socios y sus pagos/adeudos para evaluar vencimientos y saldos pendientes. | Con 10 registros de socios de prueba con distintas fechas y abonos, procesa los 10 sin omitir ninguno. | Debe |
| **RF2** | El sistema genera recordatorio de cobro 3 días antes de la fecha de vencimiento cuando exista saldo pendiente mayor a $0. | Con 2 socios a 3 días de vencer y saldo > $0, genera los 2 recordatorios (-3 días) con el saldo actual. | Debe |
| **RF3** | El sistema genera recordatorio de cobro el mismo día del vencimiento cuando el socio tenga saldo pendiente mayor a $0. | Con 2 socios con vencimiento en la fecha actual y saldo > $0, genera los 2 recordatorios (día 0). | Debe |
| **RF4** | El sistema genera recordatorio de cobro 3 días después del vencimiento si sigue existiendo saldo pendiente. | Con 2 socios con 3 días de retraso y saldo > $0, genera los 2 recordatorios (+3 días) indicando el atraso. | Debe |
| **RF5** | **Restricción del caso (Pagos parciales):** Al llegar un comprobante o abono parcial, el sistema resta el monto al saldo pendiente, admite varios pagos parciales y solo marca `Pagado` cuando el saldo llega a `$0`. | Con una mensualidad de $500, al registrar un pago parcial de $200 deja saldo de $300 (`Parcial`); al registrar otro abono de $300 deja saldo de `$0` (`Pagado`). | Debe |
| **RF6** | El sistema suspende el acceso del socio a los 10 días o más de vencimiento si no ha cubierto el total (incluyendo pagos parciales incompletos). | Con 2 socios con >= 10 días de atraso y saldo > $0, cambia su estado de acceso a `Suspendido` y lo reporta al responsable. | Debe |
| **RF7** | El sistema valida los datos de entrada y reporta registros con errores (montos negativos, fechas inválidas o socios inexistentes) sin detener el resto del lote. | Con 5 registros válidos y 2 con error, anota los 2 errores en el reporte y procesa los 5 válidos completos. | Debe |

## Requisitos No Funcionales

| ID | Requisito | Se cumple si… | Prioridad |
|---|---|---|---|
| **RNF1** | **Ejecución en la nube sin interfaz web:** El flujo corre automáticamente en la nube (GitHub Actions con Python) sin depender de computadoras encendidas ni archivos HTML/interfaz web. | Con las computadoras cerradas, se dispara en la nube y genera el resultado y reporte del proceso. | Debe |
| **RNF2** | **Sin secretos ni credenciales en código:** Ninguna contraseña, token o clave se escribe dentro del código ni del repositorio. | Al revisar los archivos en GitHub, no hay contraseñas ni tokens en texto plano (se usan secretos/variables de entorno si aplica). | Debe |
| **RNF3** | **Trazabilidad y commits del equipo:** Todo el código en Python, su workflow y las evidencias viven en GitHub con commits de ambos integrantes y versiones coincidentes. | El repositorio tiene el código, el workflow, versiones fijadas y commits propios de ambos integrantes.. | Debe |
