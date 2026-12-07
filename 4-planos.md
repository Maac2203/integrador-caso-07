# Misión 4. Los planos — Bunker Gym (Caso 07)

## Diagrama de casos de uso

```mermaid
flowchart LR
    Socio(["Socio"])
    Admin(["Administrador / Recepción"])
    Sistema[("Cobranza Bunker Gym\n(Python + GitHub Actions)")]
    Correo(["Servicio de Correo"])

    Socio -->|"Envía abono o comprobante"| Sistema
    Admin -->|"Revisa reporte y excepciones"| Sistema
    Sistema -->|"Envía recordatorios (-3, 0, +3 días)"| Correo
    Sistema -->|"Actualiza saldo, pagos parciales y suspensión (10 días)"| Admin
```

## Diagrama de clases

```mermaid
classDiagram
    class Socio {
        +String idSocio
        +String nombre
        +String correo
        +Float montoMensualidad
        +Float saldoPendiente
        +String fechaVencimiento
        +String estadoAcceso
        +registrarPagoParcial(monto)
        +calcularDiasAtraso(fechaActual)
        +actualizarEstado(fechaActual)
    }

    class Pago {
        +String idPago
        +String idSocio
        +Float monto
        +String fechaPago
        +String referencia
        +validarMonto()
    }

    class Notificacion {
        +String idSocio
        +String tipoAviso
        +String mensaje
        +enviar()
    }

    class GestorCobranza {
        +cargarSocios()
        +procesarPagos()
        +evaluarRecordatorios()
        +aplicarSuspensiones()
        +generarReporte()
    }

    GestorCobranza "1" --> "*" Socio : administra
    Socio "1" --> "*" Pago : recibe
    GestorCobranza "1" --> "*" Notificacion : emite
```

## Tabla de trazabilidad

| Requisito | Caso de uso | Clase | Paso del flujo |
|---|---|---|---|
| **RF1** | Leer padrón de socios | `GestorCobranza`, `Socio` | 1. Cargar y validar datos |
| **RF2** | Enviar recordatorio 3 días antes | `Socio`, `Notificacion` | 3. Evaluar fechas (-3 días) |
| **RF3** | Enviar recordatorio el día de vencimiento | `Socio`, `Notificacion` | 3. Evaluar fechas (día 0) |
| **RF4** | Enviar recordatorio 3 días después | `Socio`, `Notificacion` | 3. Evaluar fechas (+3 días) |
| **RF5** | Registrar pagos parciales y calcular saldo | `Pago`, `Socio` | 2. Aplicar pagos parciales |
| **RF6** | Suspender acceso a los 10 días sin liquidar | `Socio`, `Notificacion` | 4. Suspender a >= 10 días |
| **RF7** | Validar datos y reportar errores sin detener el lote | `GestorCobranza`, `Pago` | 1. Validar / 5. Reportar |
| **RNF1** | Ejecutar en la nube sin interfaz web | `GestorCobranza` | Disparador en GitHub Actions |
| **RNF2** | No guardar secretos ni credenciales en código | `Notificacion`, `GestorCobranza` | Variables de entorno / secretos |
| **RNF3** | Mantener código y versiones en GitHub | `GestorCobranza` | Workflow `.yml` y commits |
