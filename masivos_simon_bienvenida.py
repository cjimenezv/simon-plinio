# enviar_mensajes.py
import psycopg2
import psycopg2.extras # <-- ¡Añade esta línea!
#import pymssql
from dotenv import load_dotenv
import json
import csv

from flask import Flask, request
from twilio.rest import Client
import os

# Cargar variables de entorno
load_dotenv()

# Init the Flask App
app = Flask(__name__)

# Twilio credentials (should be set as environment variables in a real application)
account_sid = 'AC0ca81a8d***********42aa090eeafc5'
auth_token = '9e348b8eeb*******2419cc0225'
client = Client(account_sid, auth_token)

TWILIO_WHATSAPP_NUMBER = 'whatsapp:+573105511862'

##########################################################################################
##########################################################################################
#######################################   DATOS PROCESADOS  ##########################################
##########################################################################################
##########################################################################################

#PROCESSED_FILE = '/home/manuelarias/DataPro/SIMON_CHAT/solicitudes_procesadas.csv'
PROCESSED_FILE = 'C:\tmp\plinio\excel'

def enviar_mensaje(numero, nombre):
    palabras = nombre.lower().title().split()
    print(f"NUMERO DE PALABRAS:{len(palabras)}")
    if len(palabras) > 1:
        nombre_inicial = palabras[0]
    else:
        nombre_inicial = ""


    message = client.messages.create(
        to=numero,
        content_variables=json.dumps({"1": nombre_inicial}),
        messaging_service_sid="MGf6fe3df10617fb336beb967d469ae8cc",
        content_sid="HX09c6eb4f8e4e24b66973de21bc09afc5",
    )
    print(f"Mensaje enviado a {numero} para {nombre_inicial}")
    

def obtener_usuarios_nuevos():
    #este es el conexion string que nos entregaron y que apunta a SQLServer
    #conn = pymssql.connect(server='192.168.50.38\\DW_FZ', user='analitica_garaje', password=os.getenv('PASSWORD_DB_ANALITICA'), database='DW_FZ')

    #Simon: nuestra nueva configuracion
    conn_string = (
        f"host='localhost' "
        f"dbname='simontest' "
        f"user='postgres' "
        f"password='{os.getenv('PASSWORD_DB_ANALITICA')}'"
        # Puedes añadir el puerto si no es el por defecto (5432)
        f"port='5432'"
    )
    #codigo recibido
    #conn = pymssql.connect(server='simontest.c2b0eqm2mtyk.us-east-1.rds.amazonaws.com\\simontest', user='postgres', password=os.getenv('PASSWORD_DB_ANALITICA'), database='simontest')

    #simon
    try:
        conn = psycopg2.connect(conn_string)
        #original para SQLServer
        #cursor = conn.cursor(as_dict=True)

        # Simon, para PostgresQL
        cursor = conn.cursor(cursor_factory=psycopg2.extras.DictCursor) 
        
        query = '''
        SELECT "Solicitud","Servicio","Empresa","CelularCliente", "NombreCliente", "FechaServicio", "HoraLlegada", "HoraPruebas", "ServicioEjecutado"
        FROM public.Soporte_Instalaciones 
        WHERE "FechaServicio" = CURRENT_DATE 
        AND "Servicio" = 'Instalación'
        AND "ServicioEjecutado" = 'SI'
        AND "CelularCliente" IS NOT NULL
        AND "CelularCliente" != ''
        '''


        cursor.execute(query)
        usuarios = cursor.fetchall()
        conn.close()
        
        return usuarios
    
    except Exception as e:
        print(f"Error al conectar o ejecutar query en PostgreSQL: {e}")
        # Considera levantar la excepción o devolver una lista vacía
        return []

def obtener_solicitudes_procesadas():
    solicitudes = []
    
    if os.path.exists(PROCESSED_FILE):
        with open(PROCESSED_FILE, 'r', newline='') as f:
            reader = csv.reader(f)
            solicitudes = [row[0] for row in reader]
    
    return solicitudes

def guardar_solicitudes_procesadas(solicitudes_nuevas):
    with open(PROCESSED_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        for solicitud in solicitudes_nuevas:
            writer.writerow([solicitud])

def enviar_mensajes_masivos():
    usuarios_nuevos = obtener_usuarios_nuevos()
    solicitudes_procesadas = obtener_solicitudes_procesadas()

    nuevas_solicitudes = []

    for usuario in usuarios_nuevos:
        solicitud = usuario['Solicitud']
        if solicitud not in solicitudes_procesadas:
            print("NUMERO REAL",usuario['CelularCliente'])
            numero = usuario['CelularCliente']
            nombre = usuario['NombreCliente']
            enviar_mensaje(f"whatsapp:+57{numero}", nombre)
            nuevas_solicitudes.append(solicitud)
            
    guardar_solicitudes_procesadas(nuevas_solicitudes)

if __name__ == "__main__":
    enviar_mensajes_masivos()
