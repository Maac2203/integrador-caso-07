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


def construir_html(
    titulo: str,
    badge: str,
    color_acento: str,
    nombre: str,
    id_socio: str,
    saldo: float,
    vence_str: str,
    mensaje_extra: str,
) -> str:
    return f"""
    <div style="font-family: Arial, Helvetica, sans-serif; max-width: 520px; margin: 0 auto; border: 1px solid #e2e8f0; border-radius: 10px; overflow: hidden; background: #ffffff;">
      <div style="background: #0f172a; color: #ffffff; padding: 18px 22px;">
        <div style="font-size: 12px; letter-spacing: 1px; text-transform: uppercase; color: #94a3b8;">Bunker Gym • Control de Membresías</div>
        <h2 style="margin: 6px 0 0; font-size: 20px; font-weight: 700;">{titulo}</h2>
      </div>
      <div style="padding: 22px; color: #1e293b; line-height: 1.55;">
        <span style="display: inline-block; background: {color_acento}; color: #ffffff; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 999px; margin-bottom: 14px;">
          {badge}
        </span>
        <p style="margin: 0 0 12px;">Hola <strong>{nombre}</strong> (<code>{id_socio}</code>),</p>
        <p style="margin: 0 0 16px;">{mensaje_extra}</p>
        <table style="width: 100%; border-collapse: collapse; background: #f8fafc; border-radius: 8px; overflow: hidden; margin-bottom: 16px;">
          <tr>
            <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; color: #64748b;">Saldo pendiente</td>
            <td style="padding: 10px 14px; border-bottom: 1px solid #e2e8f0; text-align: right; font-weight: 700; color: #0f172a;">${saldo:.2f}</td>
          </tr>
          <tr>
            <td style="padding: 10px 14px; color: #64748b;">Fecha de vencimiento</td>
            <td style="padding: 10px 14px; text-align: right; font-weight: 700; color: #0f172a;">{vence_str}</td>
          </tr>
        </table>
        <p style="margin: 0; font-size: 13px; color: #64748b;">Si ya realizaste tu pago en recepción o transferencia, ignora este aviso o compártenos tu comprobante.</p>
      </div>
    </div>
    """


def enviar_correo(destinatario: str, asunto: str, texto_plano: str, html_cuerpo: str) -> str:
    if not gmail_user or not gmail_pass or not destinatario or destinatario.endswith("@example.com"):
        return "Omitido (sin credenciales o correo de ejemplo)"

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = f"Bunker Gym Cobranza <{gmail_user}>"
    msg["To"] = destinatario
    msg.set_content(texto_plano)
    msg.add_alternative(html_cuerpo, subtype="html")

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
        texto_plano = (
            f"Hola {socio['nombre']}, tu membresía presenta {dias_atraso} días de atraso "
            f"con saldo de ${saldo:.2f} y ha pasado a estado Suspendido."
        )
        html_cuerpo = construir_html(
            titulo="Membresía suspendida por atraso",
            badge="SUSPENDIDO",
            color_acento="#dc2626",
            nombre=socio["nombre"],
            id_socio=socio["id_socio"],
            saldo=saldo,
            vence_str=socio["fecha_vencimiento"].isoformat(),
            mensaje_extra=f"Tu membresía acumula <strong>{dias_atraso} días de atraso</strong> sin liquidar y por política del gimnasio ha pasado a estado <strong>Suspendido</strong>.",
        )
        st = enviar_correo(
            socio["correo"],
            "Bunker Gym — Aviso de suspensión de membresía",
            texto_plano,
            html_cuerpo,
        )
        suspensiones.append(f"{socio['nombre']} ({socio['id_socio']}) - {dias_atraso}d - ${saldo:.2f} [Correo: {st}]")
    elif saldo > 0 and dias_atraso in (-3, 0, 3):
        texto_plano = (
            f"Hola {socio['nombre']}, te recordamos tu saldo pendiente de ${saldo:.2f} "
            f"con vencimiento {socio['fecha_vencimiento'].isoformat()}."
        )
        html_cuerpo = construir_html(
            titulo="Recordatorio de mensualidad",
            badge=f"DÍA RELATIVO: {dias_atraso:+d}",
            color_acento="#2563eb",
            nombre=socio["nombre"],
            id_socio=socio["id_socio"],
            saldo=saldo,
            vence_str=socio["fecha_vencimiento"].isoformat(),
            mensaje_extra="Te compartimos el estado actual de tu mensualidad para mantener tu acceso sin contratiempos.",
        )
        st = enviar_correo(
            socio["correo"],
            "Bunker Gym — Recordatorio de pago de mensualidad",
            texto_plano,
            html_cuerpo,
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
