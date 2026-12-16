"""Carga Shoppy en vuestro BigQuery y crea las vistas del taller de Data Studio.

Uso, desde la carpeta Talleres/04_Data_Studio:

    uv run --with google-cloud-bigquery --with pydata-google-auth python cargar_shoppy.py ID-DE-VUESTRO-PROYECTO

Se puede ejecutar las veces que haga falta: cada vez reemplaza las tablas y las vistas.
Os servirá también para recargar los datos cuando el Sandbox los borre (a los 60 días).
"""
import sys
from pathlib import Path

import google.auth
import google.auth.exceptions
from google.cloud import bigquery

CARPETA = Path(__file__).parent
DATOS = CARPETA / "data" / "shoppy_csv"
SQL = CARPETA / "sql"
DATASET = "shoppy"
UBICACION = "EU"

ESQUEMAS = {
    "categories": "category_id:INT64,name:STRING,description:STRING",
    "customers": "customer_id:INT64,first_name:STRING,last_name:STRING,email:STRING,phone:STRING,"
                 "country:STRING,city:STRING,acquisition_channel:STRING,registration_date:DATE",
    "orders": "order_id:INT64,customer_id:INT64,order_date:DATETIME,status:STRING,shipping_country:STRING,"
              "shipping_city:STRING,shipping_address:STRING,shipped_date:DATE,delivered_date:DATE",
    "order_items": "order_item_id:INT64,order_id:INT64,product_id:INT64,quantity:INT64,unit_price:FLOAT64,discount:FLOAT64",
    "payments": "payment_id:INT64,order_id:INT64,amount:FLOAT64,payment_date:DATETIME,payment_method:STRING,status:STRING",
    "products": "product_id:INT64,name:STRING,description:STRING,category_id:INT64,brand:STRING,price:FLOAT64,"
                "cost:FLOAT64,stock_quantity:INT64,is_active:BOOL,created_at:DATE",
    "reviews": "review_id:INT64,order_item_id:INT64,rating:INT64,comment:STRING,review_date:DATETIME",
    "objetivos": "category_id:INT64,mes:DATE,objetivo:INT64",
}


def esquema(texto):
    return [bigquery.SchemaField(*campo.split(":")) for campo in texto.split(",")]


def main(proyecto):
    try:
        # En Cloud Shell (o con gcloud configurado) ya hay credenciales.
        credenciales, _ = google.auth.default(scopes=["https://www.googleapis.com/auth/bigquery"])
    except google.auth.exceptions.DefaultCredentialsError:
        # En vuestro ordenador: se abre el navegador para iniciar sesión.
        import pydata_google_auth
        credenciales = pydata_google_auth.get_user_credentials(["https://www.googleapis.com/auth/bigquery"])
    cliente = bigquery.Client(project=proyecto, credentials=credenciales, location=UBICACION)

    dataset = bigquery.Dataset(f"{proyecto}.{DATASET}")
    dataset.location = UBICACION
    cliente.create_dataset(dataset, exists_ok=True)
    print(f"Dataset {proyecto}.{DATASET} listo")

    for tabla, campos in ESQUEMAS.items():
        config = bigquery.LoadJobConfig(
            schema=esquema(campos),
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            write_disposition="WRITE_TRUNCATE",
        )
        with open(DATOS / f"{tabla}.csv", "rb") as f:
            cliente.load_table_from_file(f, f"{proyecto}.{DATASET}.{tabla}", job_config=config).result()
        print(f"  {tabla:12} {cliente.get_table(f'{proyecto}.{DATASET}.{tabla}').num_rows:>6} filas")

    # Los .sql usan `shoppy.tabla`; aquí se añade vuestro proyecto para que las vistas
    # funcionen también cuando las consulta otro proyecto (por ejemplo, Data Studio).
    def leer(nombre):
        return (SQL / nombre).read_text(encoding="utf-8").replace("`shoppy.", f"`{proyecto}.shoppy.")

    for nombre in ["02_vista_ventas.sql", "03_vista_objetivos.sql"]:
        cliente.query(leer(nombre)).result()
        print(f"Vista creada: {nombre}")

    print("\nComprobación:")
    filas = cliente.query(leer("01_comprobar_carga.sql")).result()
    bien = True
    for fila in filas:
        marca = "ok" if fila.filas == fila.esperadas else "REVISAR"
        bien &= fila.filas == fila.esperadas
        print(f"  {fila.tabla:12} {fila.filas:>6} / {fila.esperadas:<6} {marca}")
    print("\nTodo listo antes de la sesión." if bien else "\nAlguna tabla no cuadra: volved a ejecutar el script.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Falta el ID del proyecto: python cargar_shoppy.py ID-DE-VUESTRO-PROYECTO")
    main(sys.argv[1])
