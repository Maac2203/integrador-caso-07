import csv
import io
import json
import os
from datetime import date, datetime
from pathlib import Path

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

BASE = Path(__file__).resolve().parent
RUTA_REPORTE = BASE / "reporte_cobranza.md"

fecha_texto = os.getenv("FECHA_PRUEBA", "").strip()
if fecha_texto:
    fecha_hoy = datetime.strptime(fecha_texto, "%Y-%m-%d").date()
else:
    fecha_hoy = date.today()

creds_raw = os.getenv("GOOGLE_CREDENTIALS", "").strip()
sheet_id = os.getenv("SHEET_ID", "").strip()

if not creds_raw or not sheet_id:
    raise RuntimeError("Faltan los secretos GOOGLE_CREDENTIALS o SHEET_ID")

creds_info = json.loads(creds_raw)
scopes = ["https://www.googleapis.com/auth/spreadsheets"]
creds = Credentials.from_service_account_info(creds_info, scopes=scopes)
servicio = build("sheets", "v4", credentials=creds).spreadsheets()


def leer_pestana(nombre_pestana: str) -> list[dict[str, str]]:
    res = servicio.values().get(spreadsheetId=sheet_id, range=f"{nombre_pestana}!A:Z").execute()
    filas = res.get("values", [])
    if len(filas) < 2:
        return []
    encabezados = [c.strip() for c in filas[0]]
    registros = []
    for fila in filas[1:]:
        fila_pad = fila + [""] * (len(encabezados) - len(fila))
        registros.append({encabezados[i]: fila_pad[i].strip() for i in range(len(encabezados))})
    return registros


def escribir_pestana(nombre_pestana: str, filas: list[list[str]]) -> None:
    servicio.values().clear(spreadsheetId=sheet_id, range=f"{nombre_pestana}!A:Z").execute()
    servicio.values().update(
        spreadsheetId=sheet_id,
        range=f"{nombre_pestana}!A1",
        valueInputOption="USER_ENTERED",
        body={"values": filas},
    ).execute()


def limpiar_numero(texto: str) -> float:
    limpio = texto.replace("$", "").replace(",", "").strip()
    return float(limpio)


socios = {}
errores = []
recordatorios = []
suspensiones = []

# 1. Leer pestaña Socios
for fila in leer_pestana("Socios"):
    try:
        id_s = fila["id_socio"]
        nombre = fila["nombre"]
        correo = fila["correo"]
        mensualidad = limpiar_numero(fila["monto_mensualidad"])
        saldo = limpiar_numero(fila["saldo_pendiente"])
        vence = datetime.strptime(fila["fecha_vencimiento"], "%Y-%m-%d").date()
        estado = fila["estado"] or "Pendiente"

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

# 2. Aplicar pagos parciales desde pestaña Pagos
for pago in leer_pestana("Pagos"):
    try:
        id_p = pago.get("id_pago", "")
        id_s = pago["id_socio"]
        monto = limpiar_numero(pago["monto"])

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

# 4. Guardar pestaña Socios actualizada y CSV local de respaldo
encabezados_socios = [
    "id_socio",
    "nombre",
    "correo",
    "monto_mensualidad",
    "saldo_pendiente",
    "fecha_vencimiento",
    "estado",
]
filas_socios = [encabezados_socios]
for s in socios.values():
    filas_socios.append([
        s["id_socio"],
        s["nombre"],
        s["correo"],
        f"{s['monto_mensualidad']:.2f}",
        f"{s['saldo_pendiente']:.2f}",
        s["fecha_vencimiento"].isoformat(),
        s["estado"],
    ])

escribir_pestana("Socios", filas_socios)

buf = io.StringIO()
escritor_csv = csv.DictWriter(buf, fieldnames=encabezados_socios, lineterminator="\n")
escritor_csv.writeheader()
for fila in filas_socios[1:]:
    escritor_csv.writerow(dict(zip(encabezados_socios, fila)))
(BASE / "socios.csv").write_text(buf.getvalue(), encoding="utf-8")

# 5. Escribir pestaña Reporte y reporte_cobranza.md
resumen_texto = (
    f"Socios: {len(socios)} | Recordatorios: {len(recordatorios)} | "
    f"Suspensiones: {len(suspensiones)} | Errores: {len(errores)}"
)
detalle_texto = (
    "Recordatorios: " + (" / ".join(recordatorios) if recordatorios else "Ninguno")
    + " || Suspensiones: " + (" / ".join(suspensiones) if suspensiones else "Ninguna")
    + " || Errores: " + (" / ".join(errores) if errores else "Ninguno")
)
escribir_pestana(
    "Reporte",
    [
        ["fecha_ejecucion", "resumen", "detalle"],
        [fecha_hoy.isoformat(), resumen_texto, detalle_texto],
    ],
)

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
