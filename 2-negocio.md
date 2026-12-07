# Misión 2. El negocio — Bunker Gym

## Lienzo de Modelo de Negocio

| Bloque | Descripción para Bunker Gym |
|---|---|
| **1. Segmentos de clientes** | Jóvenes y adultos (16 a 55 años) residentes en la zona local interesados en entrenamiento de fuerza, cardio y acondicionamiento físico mediante membresías mensuales. |
| **2. Propuesta de valor** | Acceso a instalaciones equipadas, seguimiento transparente de membresías, recordatorios puntuales de pago y flexibilidad de abonos (pagos parciales) sin suspensiones inesperadas por olvido. |
| **3. Canales** | Recepción física del gimnasio, correo electrónico para avisos y comprobantes, y notificaciones administrativas para el encargado. |
| **4. Relación con clientes** | Atención directa en recepción combinada con comunicación automatizada sobre fechas de vencimiento, saldos pendientes y estado de acceso. |
| **5. Fuentes de ingreso** | Cobro de mensualidades recurrentes, inscripciones nuevas y liquidación de saldos por pagos parciales. |
| **6. Recursos clave** | Instalaciones y equipo de gimnasio, padrón de socios en repositorio/hoja de datos, flujo automatizado de cobranza en Python y personal de recepción. |
| **7. Actividades clave** | Registro de socios, control de fechas de corte, envío de recordatorios (-3, 0 y +3 días), registro de pagos parciales, cálculo de saldos y suspensión de acceso a los 10 días. |
| **8. Socios clave** | Proveedores de mantenimiento de equipo, servicios de nube (GitHub) y plataformas de transferencia bancaria para pagos de socios. |
| **9. Estructura de costos** | Renta y mantenimiento del local, servicios básicos (luz, agua, internet), sueldos de entrenadores/recepción y herramientas en la nube en nivel gratuito. |

## Ahorro estimado por automatización

* **Tiempo actual por operación manual:** Revisar fecha de corte de cada socio, calcular saldo restante cuando hay pagos parciales, redactar el aviso o marcar suspensión toma **6 minutos por operación**.
* **Operaciones por semana:** **50 operaciones por semana** (recordatorios preventivos, de vencimiento, de atraso, registro de abonos y revisiones de suspensión).
* **Cálculo semanal:** `6 minutos × 50 operaciones = 300 minutos (5 horas a la semana)`.
* **Tiempo con el flujo automatizado:** **10 minutos a la semana** (solo supervisión del reporte final y excepciones).
* **Ahorro neto estimado:** **290 minutos (4 horas y 50 minutos) por semana**, equivalentes a **~19.3 horas al mes**, eliminando errores de cálculo en pagos parciales y fugas de ingresos por accesos vencidos..
