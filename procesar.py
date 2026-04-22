import csv
import json
import os
import datetime

DATA_FILE    = "data.txt"
RESULT_FILE  = "resultado.txt"
LOG_FILE     = "backup.log"
VERSION      = os.environ.get("VERSION", "v1.0")

timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

with open(DATA_FILE, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    estados = list(reader)

for e in estados:
    e["Temperatura"]       = float(e["Temperatura"])
    e["Humedad"]           = float(e["Humedad"])
    e["Costo_Alojamiento"] = float(e["Costo_Alojamiento"])
    e["Costo_Transporte"]  = float(e["Costo_Transporte"])
    e["Dias_Promedio"]     = float(e["Dias_Promedio"])
    e["Tiempo_Traslado"]   = float(e["Tiempo_Traslado"])
    e["Costo_Total"]       = e["Costo_Alojamiento"] + e["Costo_Transporte"]

calientes   = [e for e in estados if e["Temperatura"] >= 28]
humidos     = [e for e in estados if e["Humedad"] >= 70]
economicos  = sorted(estados, key=lambda x: x["Costo_Total"])[:5]
caros       = sorted(estados, key=lambda x: x["Costo_Total"], reverse=True)[:5]
cercanos    = [e for e in estados if e["Tiempo_Traslado"] <= 5]

avg_temp    = sum(e["Temperatura"] for e in estados) / len(estados)
avg_costo   = sum(e["Costo_Total"] for e in estados) / len(estados)
max_temp    = max(estados, key=lambda x: x["Temperatura"])
min_costo   = min(estados, key=lambda x: x["Costo_Total"])

lines = []
lines.append("=" * 60)
lines.append("  REPORTE DE ESTADOS DE MEXICO")
lines.append(f"  Generado: {timestamp}  |  Version: {VERSION}")
lines.append("=" * 60)

lines.append(f"\nTotal de estados procesados: {len(estados)}")
lines.append(f"Temperatura promedio: {avg_temp:.1f} grados")
lines.append(f"Costo total promedio: ${avg_costo:,.0f} MXN")
lines.append(f"Estado mas calido: {max_temp['Estado']} ({max_temp['Temperatura']} grados)")
lines.append(f"Estado mas economico: {min_costo['Estado']} (${min_costo['Costo_Total']:,.0f} MXN)")

lines.append(f"\n--- ESTADOS CALIDOS (>= 28 grados) ---")
for e in calientes:
    lines.append(f"  {e['Estado']:<25} {e['Temperatura']} grados")

lines.append(f"\n--- ESTADOS CON ALTA HUMEDAD (>= 70%) ---")
for e in humidos:
    lines.append(f"  {e['Estado']:<25} {e['Humedad']}%")

lines.append(f"\n--- TOP 5 MAS ECONOMICOS (Alojamiento + Transporte) ---")
for i, e in enumerate(economicos, 1):
    lines.append(f"  {i}. {e['Estado']:<23} ${e['Costo_Total']:,.0f} MXN")

lines.append(f"\n--- TOP 5 MAS CAROS ---")
for i, e in enumerate(caros, 1):
    lines.append(f"  {i}. {e['Estado']:<23} ${e['Costo_Total']:,.0f} MXN")

lines.append(f"\n--- ESTADOS CERCANOS A CDMX (<= 5 horas) ---")
for e in cercanos:
    lines.append(f"  {e['Estado']:<25} {e['Tiempo_Traslado']} horas")

lines.append("\n" + "=" * 60)

resultado = "\n".join(lines)
with open(RESULT_FILE, "w", encoding="utf-8") as f:
    f.write(resultado)

print(resultado)

log_entry = f"""
========================================
BACKUP LOG - {timestamp}
========================================
Version          : {VERSION}
Archivo entrada  : {DATA_FILE}
Archivo salida   : {RESULT_FILE}
Estados leidos   : {len(estados)}
Filtros aplicados:
  - Se filtraron {len(calientes)} estados con temperatura >= 28 grados
  - Se filtraron {len(humidos)} estados con humedad >= 70%
  - Se identificaron {len(cercanos)} estados cercanos a CDMX
  - Se calculo costo total para los {len(estados)} estados
  - Se ordeno ranking de 5 mas economicos y 5 mas caros
Build ID         : {os.environ.get("CODEBUILD_BUILD_ID", "local")}
Commit           : {os.environ.get("CODEBUILD_RESOLVED_SOURCE_VERSION", "local")[:8]}
----------------------------------------
"""

with open(LOG_FILE, "a", encoding="utf-8") as f:
    f.write(log_entry)

print(f"\nbackup.log actualizado.")
print(f"resultado.txt generado con {len(lines)} lineas.")
