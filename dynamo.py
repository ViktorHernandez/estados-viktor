import boto3
import csv
import sys
import os
from boto3.dynamodb.conditions import Key
from decimal import Decimal

TABLA_NOMBRE = "EstadosMexico"
REGION       = "us-east-1"
DATA_FILE    = "data.txt"

dynamo = boto3.resource("dynamodb", region_name=REGION)

def crear_tabla():
    client = boto3.client("dynamodb", region_name=REGION)
    tablas = client.list_tables()["TableNames"]
    if TABLA_NOMBRE in tablas:
        print(f"La tabla '{TABLA_NOMBRE}' ya existe.")
        return dynamo.Table(TABLA_NOMBRE)

    print(f"Creando tabla '{TABLA_NOMBRE}'...")
    tabla = dynamo.create_table(
        TableName=TABLA_NOMBRE,
        KeySchema=[
            {"AttributeName": "Estado", "KeyType": "HASH"}
        ],
        AttributeDefinitions=[
            {"AttributeName": "Estado", "AttributeType": "S"}
        ],
        BillingMode="PAY_PER_REQUEST"
    )
    tabla.wait_until_exists()
    print(f"Tabla '{TABLA_NOMBRE}' creada correctamente.")
    return tabla

def cargar_estados(tabla):
    print(f"\nCargando datos desde '{DATA_FILE}'...")
    with open(DATA_FILE, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        estados = list(reader)

    with tabla.batch_writer() as batch:
        for e in estados:
            costo_total = int(e["Costo_Alojamiento"]) + int(e["Costo_Transporte"])
            batch.put_item(Item={
                "Estado":            e["Estado"],
                "Temperatura":       Decimal(e["Temperatura"]),
                "Humedad":           Decimal(e["Humedad"]),
                "Costo_Alojamiento": Decimal(e["Costo_Alojamiento"]),
                "Costo_Transporte":  Decimal(e["Costo_Transporte"]),
                "Costo_Total":       Decimal(str(costo_total)),
                "Dias_Promedio":     Decimal(e["Dias_Promedio"]),
                "Tiempo_Traslado":   Decimal(e["Tiempo_Traslado"])
            })

    print(f"{len(estados)} estados cargados en DynamoDB correctamente.")
    return len(estados)

def consultar_estado(tabla, nombre_estado):
    print(f"\nConsultando estado: '{nombre_estado}'...")
    resp = tabla.get_item(Key={"Estado": nombre_estado})

    if "Item" not in resp:
        print(f"No se encontro el estado '{nombre_estado}' en DynamoDB.")
        print("Estados disponibles: consulta con nombre exacto (ej: Jalisco, Sonora, Yucatan)")
        return None

    item = resp["Item"]
    print("\n" + "=" * 50)
    print(f"  INFORMACION DE: {item['Estado'].upper()}")
    print("=" * 50)
    print(f"  Temperatura       : {item['Temperatura']} grados C")
    print(f"  Humedad           : {item['Humedad']}%")
    print(f"  Costo Alojamiento : ${item['Costo_Alojamiento']} MXN / noche")
    print(f"  Costo Transporte  : ${item['Costo_Transporte']} MXN")
    print(f"  Costo Total       : ${item['Costo_Total']} MXN")
    print(f"  Dias Promedio     : {item['Dias_Promedio']} dias")
    print(f"  Tiempo Traslado   : {item['Tiempo_Traslado']} horas desde CDMX")
    print("=" * 50)
    return item

def listar_estados(tabla):
    resp = tabla.scan(ProjectionExpression="Estado")
    nombres = sorted([i["Estado"] for i in resp["Items"]])
    print("\nEstados disponibles en DynamoDB:")
    for i, nombre in enumerate(nombres, 1):
        print(f"  {i:2}. {nombre}")
    return nombres

def main():
    tabla = crear_tabla()

    if len(sys.argv) > 1 and sys.argv[1] == "--cargar":
        cargar_estados(tabla)
        return

    if len(sys.argv) > 1 and sys.argv[1] == "--listar":
        listar_estados(tabla)
        return

    if len(sys.argv) > 1 and sys.argv[1] == "--consultar":
        if len(sys.argv) < 3:
            print("Uso: python dynamo.py --consultar <NombreEstado>")
            return
        nombre = " ".join(sys.argv[2:])
        consultar_estado(tabla, nombre)
        return

    print("\nComandos disponibles:")
    print("  python dynamo.py --cargar              Crea tabla y carga todos los estados")
    print("  python dynamo.py --listar              Lista todos los estados en la tabla")
    print("  python dynamo.py --consultar <Estado>  Consulta un estado especifico")
    print("\nEjemplos:")
    print("  python dynamo.py --cargar")
    print("  python dynamo.py --consultar Jalisco")
    print("  python dynamo.py --consultar Baja California")

if __name__ == "__main__":
    main()
