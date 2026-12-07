import csv
import os
from datetime import date, datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
RUTA_SOCIOS = BASE / "socios.csv"
RUTA_PAGOS = BASE / "pagos.csv"
RUTA_REPORTE = BASE / "reporte_cobranza.md"

fecha_texto = os.getenv("FECHA_PRUEBA", "").strip()
if fecha_texto:
    fecha_hoy = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
else:
    fecha_hoy = date.today()

socios = {}
errores = []
recordatorios = []
suspensiones = []

# 1. Leer socios.csv
with open(RUTA_SOCIOS, "r", encoding="utf-8", newline="") as f:
    for fila in csv.DictReader(f):
        try:
            id_s = fila["id_socio"].strip()
            nombre = fila["nombre"].strip()
            correo = fila["correo"].strip()
            mensualidad = float(fila["monto_mensualidad"])
            saldo = float(fila["saldo_pendiente"])
            vence = datetime.strptime(fila["fecha_vencimiento"].strip(), "%Y-%m-%d").date()
            estado = fila["estado"].strip()

            if not id_s or not nombre or mensualidad <= 0 or saldo < 0:
                raise ValueError("Dato de socio inválido")

            socios[id_s] = {
                "id_socio": id_s,
                "nombre": nombre,
                "correo": correo,
                "monto_mensualidad": mensualidad,
                "saldo_pendiente": saldo,
                "fecha_vencimiento": vence,
                "estado": estado,
            }
        except Exception as e:
            errores.append(f"Error en socio ({fila}): {e}")

# 2. Aplicar pagos parciales desde pagos.csv
if RUTA_PAGOS.exists():
    with open(RUTA_PAGOS, "r", encoding="utf-8", newline="") as f:
        for pago in csv.DictReader(f):
            try:
                id_p = pago["id_pago"].strip()
                id_s = pago["id_socio"].strip()
                monto = float(pago["monto"])

                if id_s not in socios:
                    raise ValueError(f"El socio {id_s} no existe")
                if monto <= 0:
                    raise ValueError("El monto del pago debe ser mayor a 0")

                socio = socios[id_s]
                socio["saldo_pendiente"] = round(max(0.0, socio["saldo_pendiente"] - monto), 2)

                if socio["saldo_pendiente"] == 0.0:
                    socio["estado"] = "Pagado"
                elif socio["estado"] != "Suspendido":
                    socio["estado"] = "Parcial"
            except Exception as e:
                errores.append(f"Error en pago {pago.get('id_pago', '')}: {e}")

# 3. Revisar fechas (-3, 0, +3 días) y suspensión (>= 10 días)
for socio in socios.values():
    dias_atraso = (fecha_hoy - socio["fecha_vencimiento"]).days
    saldo = socio["saldo_pendiente"]

    if saldo > 0 and dias_atraso >= 10:
        socio["estado"] = "Suspendido"
        suspensiones.append(
            f"{socio['nombre']} ({socio['id_socio']}) - {dias_atraso} días de atraso - Saldo: ${saldo:.2f}"
        )
    elif saldo > 0 and dias_atraso in (-3, 0, 3):
        recordatorios.append(
            f"{socio['nombre']} ({socio['id_socio']}) - Día relativo {dias_atraso} - Saldo: ${saldo:.2f}"
        )
    elif saldo == 0.0:
        socio["estado"] = "Pagado"

# 4. Guardar socios.csv actualizado
campos = [
    "id_socio",
    "nombre",
    "correo",
    "monto_mensualidad",
    "saldo_pendiente",
    "fecha_vencimiento",
    "estado",
]
with open(RUTA_SOCIOS, "w", encoding="utf-8", newline="") as f:
    escritor = csv.DictWriter(f, fieldnames=campos)
    escritor.writeheader()
    for s in socios.values():
        escritor.writerow({
            "id_socio": s["id_socio"],
            "nombre": s["nombre"],
            "correo": s["correo"],
            "monto_mensualidad": f"{s['monto_mensualidad']:.2f}",
            "saldo_pendiente": f"{s['saldo_pendiente']:.2f}",
            "fecha_vencimiento": s["fecha_vencimiento"].isoformat(),
            "estado": s["estado"],
        })

# 5. Escribir reporte_cobranza.md
lineas = [
    "# Reporte de Cobranza — Bunker Gym",
    f"Fecha de ejecución: {fecha_hoy.isoformat()}",
    "",
    "## Recordatorios (-3, 0, +3 días)",
]
lineas += [f"- {r}" for r in recordatorios] or ["- Ninguno"]

lineas += ["", "## Suspensiones (>= 10 días sin liquidar)"]
lineas += [f"- {sp}" for sp in suspensiones] or ["- Ninguna"]

lineas += ["", "## Errores detectados"]
lineas += [f"- {err}" for err in errores] or ["- Ninguno"]

lineas += ["", "## Estado final de socios"]
for s in socios.values():
    lineas.append(
        f"- {s['id_socio']} {s['nombre']}: {s['estado']} | Saldo: ${s['saldo_pendiente']:.2f}"
    )

RUTA_REPORTE.write_text("\n".join(lineas) + "\n", encoding="utf-8")
print("\n".join(lineas))
