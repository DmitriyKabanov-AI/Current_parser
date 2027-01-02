from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from scripts.currency_parser import main

default_args = {
    'owner': 'analyst',
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
    'start_date': datetime(2026, 1, 1),
}

with DAG(
    dag_id='currency_parser',
    default_args=default_args,
    max_active_runs=1,
    is_paused_upon_creation=False,
    schedule='0 12 * * *',  # ежедневно в 12:00 UTC
    catchup=False,
) as dag:
    run_parser = PythonOperator(
        task_id='run_currency_parser',
        python_callable=main,
    )

