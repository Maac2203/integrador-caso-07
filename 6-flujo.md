# Misión 6. Prueba de funcionamiento — Bunker Gym (Caso 07)

El flujo corre automáticamente en la nube con **GitHub Actions** ejecutando `flujo/cobranza.py` en **puro Python** conectado a Google Sheets y respaldando resultados en `flujo/` (sin computadoras encendidas ni páginas web).

```mermaid
flowchart TD
    A["Disparador en GitHub Actions"] --> B["Leer Google Sheets (Socios y Pagos)"]
    B --> C{"¿Datos válidos?"}
    C -- "No" --> D["Anotar error y seguir con el lote"]
    C -- "Sí" --> E["Aplicar pago parcial (Pagado solo si saldo == 0)"]
    D --> F["Revisar días vencimiento"]
    E --> F
    F --> G{"¿Atraso >= 10 días y saldo > 0?"}
    G -- "Sí" --> H["Marcar Suspendido y avisar"]
    G -- "No" --> I{"¿Días en -3, 0 o +3 con saldo > 0?"}
    I -- "Sí" --> J["Generar recordatorio"]
    I -- "No" --> K["Sin aviso extra"]
    H --> L["Guardar cambios, socios.csv y reporte_cobranza.md"]
    J --> L
    K --> L
