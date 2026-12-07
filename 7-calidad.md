# Misión 7. Calidad — Bunker Gym (Caso 07)

## Indicadores (antes vs. después)

| Indicador | Antes (a mano) | Después (automatizado) | Cómo se midió |
|---|---|---|---|
| **Tiempo por operación** | 6 min por operación (30 min en 5 registros) | Ejecución automática en segundos en GitHub Actions | Cronómetro midiendo el proceso manual vs. tiempo de corrida en la nube |
| **Errores en cálculo/registro** | Errores manuales en saldos parciales o fechas | 0 errores en registros válidos; errores inválidos reportados | Revisión de saldos parciales, fechas (-3, 0, +3 y >= 10 días) y registros con error |
| **Cumplimiento de suspensión a 10 días** | Riesgo de olvido o atraso al revisar a mano | 100% de socios con >= 10 días y saldo > 0 marcados como Suspendido | Verificación en `flujo/reporte_cobranza.md` y `flujo/socios.csv` |

## Pruebas de requisitos

| Prueba | Requisito | Datos de entrada | Esperado | Obtenido | Pasa |
|---|---|---|---|---|---|
| **P1** | **RF1** | `flujo/socios.csv` con 6 socios de prueba | Lee todos los socios válidos sin omitir filas | Lee los 6 socios y actualiza el reporte | Sí |
| **P2** | **RF2** | Socio con saldo > 0 a -3 días del vencimiento | Genera recordatorio de -3 días | Recordatorio generado en el reporte | Sí |
| **P3** | **RF3** | Socio con saldo > 0 en el día de vencimiento (0 días) | Genera recordatorio del día de vencimiento | Recordatorio generado en el reporte | Sí |
| **P4** | **RF4** | Socio con saldo > 0 a +3 días del vencimiento | Genera recordatorio de +3 días | Recordatorio generado en el reporte | Sí |
| **P5** | **RF5** | Abonos parciales en `flujo/pagos.csv` | Descuenta abono; marca `Pagado` solo si saldo == 0 | Saldo descontado y estado actualizado a `Parcial` o `Pagado` | Sí |
| **P6** | **RF6** | Socio con >= 10 días de atraso y saldo > 0 | Cambia estado a `Suspendido` y lo reporta | Marcado como `Suspendido` en `socios.csv` y reporte | Sí |
| **P7** | **RF7** | Pago con monto negativo (`-50.00`) y socio inexistente (`S99`) | Anota error en reporte sin detener el lote | Errores anotados y socios válidos procesados | Sí |
| **P8** | **RNF1** | Ejecución desde pestaña Actions en GitHub | Corre en la nube sin PC encendida ni HTML | Ejecutado en runner `ubuntu-latest` | Sí |
| **P9** | **RNF2** | Revisión de `flujo/cobranza.py` y `.github/workflows/cobranza.yml` | Sin contraseñas ni tokens en código | Sin credenciales en texto plano | Sí |
| **P10** | **RNF3** | Repositorio en GitHub con archivos, workflow y commits | Archivos y versiones presentes con commits del equipo | Archivos subidos y trazables en GitHub | Sí |

## Revisión de código.

| Revisión | Sí / No | Dónde (archivo y línea) | Commit de la corrección |
|---|---|---|---|
| **Hay lógica repetida en dos o más lugares** | No | `flujo/cobranza.py` | Sin cambios necesarios |
| **Hay archivos o código que no se usan** | No | Repositorio y `flujo/` | Sin cambios necesarios |
| **Las versiones del archivo coinciden con la ficha del stack** | Sí | `flujo/versiones.md` y `.github/workflows/cobranza.yml` | Commit de creación de `flujo/versiones.md` y `cobranza.yml` |
| **Hay páginas web, HTML o archivos de interfaz que el proyecto no pide** | No | Repositorio | Sin cambios necesarios |
| **Hay contraseñas o datos fijos escritos dentro del código** | No | `flujo/cobranza.py` | Sin cambios necesarios |
