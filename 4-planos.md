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
