from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import datetime, timedelta
import pytz  # Necesario para manejar zonas horarias

# Define la zona horaria como UTC-5
tz = pytz.timezone('America/Bogota')  # Cambia esto según tu ubicación

default_args = {
    'owner': 'manuelarias',
    'depends_on_past': False,
    'start_date': tz.localize(datetime(2024, 10, 24, 8, 0)),  # Ajusta el start_date al día y hora en UTC-5
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 0,  # No retries
}

dag = DAG(
    'enviar_mensajes_whatsapp',
    default_args=default_args,
    description='Envía mensajes a nuevos usuarios a las 8:35, 9:35, 10:35, 11:35, etc.',
    schedule_interval='35 8,9,10,11,12,13,14,15,16,17,18 * * 1-6',  # Ejecuta a las XX:35 desde 8 AM hasta 5:35 PM en UTC-5, de lunes a sábado
    catchup=False  # Evita ejecutar tareas pasadas
)

enviar_mensajes = BashOperator(
    task_id='enviar_mensajes_simon_bienvenida',
    bash_command='/home/manuelarias/miniconda3/envs/simon_bien/bin/python3 /home/manuelarias/DataPro/SIMON_CHAT/masivos_simon_bienvenida.py',
    dag=dag,
)
