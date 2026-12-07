import csv
import io
import json
import os
import smtplib
from datetime import date, datetime
from email.message import EmailMessage
from pathlib import Path

from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

BASE = Path(__file__).resolve().parent
RUTA_REPORTE = BASE / "reporte_cobranza.md"

fecha_texto = os.getenv("FECHA_PRUEBA", "").strip()
fecha_hoy = datetime.strptime(fecha_texto, "%Y-%m-%d").date() if fecha_texto else date.today()

creds_raw = os.getenv("GOOGLE_CREDENTIALS", "").strip()
sheet_id = os.getenv("SHEET_ID", "").strip()
gmail_user = os.getenv("GMAIL_USER", "").strip()
gmail_pass = os.getenv("GMAIL_APP_PASSWORD", "").strip()

if not creds_raw or not sheet_id:
    raise RuntimeError("Faltan los secretos GOOGLE_CREDENTIALS o SHEET_ID")

creds = Credentials.from_service_account_info(
    json.loads(creds_raw), scopes=["https://www.googleapis.com/auth/spreadsheets"]
)
servicio = build("sheets", "v4", credentials=creds).spreadsheets()


def leer_pestana(nombre: str) -> list[dict[str, str]]:
    res = servicio.values().get(spreadsheetId=sheet_id, range=f"{nombre}!A:Z").execute()
    filas = res.get("values", [])
    if len(filas) < 2:
        return []
    enc = [c.strip() for c in filas[0]]
    return [
        {enc[i]: (fila + [""] * (len(enc) - len(fila)))[i].strip() for i in range(len(enc))}
        for fila in filas[1:]
    ]


def escribir_pestana(nombre: str, filas: list[list[str]]) -> None:
    servicio.values().clear(spreadsheetId=sheet_id, range=f"{nombre}!A:Z").execute()
    servicio.values().update(
        spreadsheetId=sheet_id,
        range=f"{nombre}!A1",
        valueInputOption="USER_ENTERED",
        body={"values": filas},
    ).execute()


def limpiar_numero(texto: str) -> float:
    return float(texto.replace("$", "").replace(",", "").strip())


def enviar_correo(destinatario: str, asunto: str, cuerpo: str) -> str:
    if not gmail_user or not gmail_pass or not destinatario or destinatario.endswith("@example.com"):
        return "Omitido (sin credenciales o correo de ejemplo)"
    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = gmail_user
    msg["To"] = destinatario
    msg.set_content(cuerpo)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(gmail_user, gmail_pass)
        smtp.send_message(msg)
    return "Enviado"


socios, errores, recordatorios, suspensiones = {}, [], [], []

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

for pago in leer_pestana("Pagos"):
    try:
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

for socio in socios.values():
    dias_atraso = (fecha_hoy - socio["fecha_vencimiento"]).days
    saldo = socio["saldo_pendiente"]

    if saldo > 0 and dias_atraso >= 10:
        socio["estado"] = "Suspendido"
        st = enviar_correo(
            socio["correo"],
            "Bunker Gym — Aviso de suspensión de membresía",
            f"Hola {socio['nombre']}, tu membresía presenta {dias_atraso} días de atraso con saldo de ${saldo:.2f} y ha pasado a estado Suspendido.",
        )
        suspensiones.append(f"{socio['nombre']} ({socio['id_socio']}) - {dias_atraso}d - ${saldo:.2f} [Correo: {st}]")
    elif saldo > 0 and dias_atraso in (-3, 0, 3):
        st = enviar_correo(
            socio["correo"],
            "Bunker Gym — Recordatorio de pago de mensualidad",
            f"Hola {socio['nombre']}, te recordamos tu saldo pendiente de ${saldo:.2f} con vencimiento {socio['fecha_vencimiento'].isoformat()}.",
        )
        recordatorios.append(f"{socio['nombre']} ({socio['id_socio']}) - Día {dias_atraso} - ${saldo:.2f} [Correo: {st}]")
    elif saldo == 0.0:
        socio["estado"] = "Pagado"

enc_socios = ["id_socio", "nombre", "correo", "monto_mensualidad", "saldo_pendiente", "fecha_vencimiento", "estado"]
filas_socios = [enc_socios] + [
    [
        s["id_socio"],
        s["nombre"],
        s["correo"],
        f"{s['monto_mensualidad']:.2f}",
        f"{s['saldo_pendiente']:.2f}",
        s["fecha_vencimiento"].isoformat(),
        s["estado"],
    ]
    for s in socios.values()
]
escribir_pestana("Socios", filas_socios)

buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=enc_socios, lineterminator="\n")
w.writeheader()
for f in filas_socios[1:]:
    w.writerow(dict(zip(enc_socios, f)))
(BASE / "socios.csv").write_text(buf.getvalue(), encoding="utf-8")

resumen = f"Socios: {len(socios)} | Recordatorios: {len(recordatorios)} | Suspensiones: {len(suspensiones)} | Errores: {len(errores)}"
detalle = (
    "Recordatorios: " + (" / ".join(recordatorios) if recordatorios else "Ninguno")
    + " || Suspensiones: " + (" / ".join(suspensiones) if suspensiones else "Ninguna")
    + " || Errores: " + (" / ".join(errores) if errores else "Ninguno")
)
escribir_pestana("Reporte", [["fecha_ejecucion", "resumen", "detalle"], [fecha_hoy.isoformat(), resumen, detalle]])

lineas = [
    "# Reporte de Cobranza — Bunker Gym",
    f"Fecha de ejecución: {fecha_hoy.isoformat()}",
    "",
    "## Recordatorios (-3, 0, +3 días)",
    *([f"- {r}" for r in recordatorios] or ["- Ninguno"]),
    "",
    "## Suspensiones (>= 10 días sin liquidar)",
    *([f"- {sp}" for sp in suspensiones] or ["- Ninguna"]),
    "",
    "## Errores detectados",
    *([f"- {err}" for err in errores] or ["- Ninguno"]),
    "",
    "## Estado final de socios",
    *[f"- {s['id_socio']} {s['nombre']}: {s['estado']} | Saldo: ${s['saldo_pendiente']:.2f}" for s in socios.values()],
]
RUTA_REPORTE.write_text("\n".join(lineas) + "\n", encoding="utf-8")
print("\n".join(lineas))
