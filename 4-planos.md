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
