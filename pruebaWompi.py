import pandas as pd


# lectura de archivo de transacciones

ruta_archivo = r"C:\Users\marle\OneDrive\Documentos\WOMPI\archivo\transactions_50k.jsonl"

df_archivo = pd.read_json(ruta_archivo, lines = True)
#print(df_archivo.head(15))


# limpieza de datos

#Validar si existen duplicados y enviarlos a un dataframe para validacion
df_duplicados = df_archivo[df_archivo.duplicated(subset=['id'], keep='first')]
#Elimina duplicados si los hay en la columna id
df_archivo = df_archivo.drop_duplicates(subset=['id'], keep=False)
#validar si existen valores nulos y enviarlos a un dataframe
df_nulos = df_archivo[df_archivo['amount_in_cents'].isnull()]
#Si existen valores nulos colocar reemplazar por 0 en el campo amount_in_cen
df_archivo['amount_in_cents'] = df_archivo['amount_in_cents'] .fillna(0)


# Agregar campos solicitados

# extraer los campos del diccionario payment_method_type en columnas
df_columnas = pd.json_normalize(df_archivo['payment_method_type'])

# convertir  campo  bin en numerico
df_columnas['bin'] = pd.to_numeric(df_columnas['extra.bin'], errors='coerce')
df_columnas['dia'] = pd.to_datetime(df_archivo['created_at'], errors='coerce').dt.date
df_columnas['id'] = df_archivo['id']
df_columnas['status'] = df_archivo['status']
df_columnas['amount_in_cents'] = df_archivo['amount_in_cents']

#Fliltrar por estatus aprobado
df_filtrado = df_columnas[df_columnas['status'] == 'APPROVED']

#Creacion de la vista  con los campos solicitados

df_vista = df_filtrado.groupby(['bin', 'dia']).agg(
    cantidad_transacciones=('id', 'count'),
    monto_total_aprobado=('amount_in_cents', 'sum')
).reset_index()

#print(df_vista)       

#Guardar la vista en un archivo parquet
ruta_salida = r"C:\Users\marle\OneDrive\Documentos\WOMPI\archivo\vista_agregada.parquet"
df_vista.to_parquet(ruta_salida, index=False)   
print(df_vista)

            
            
