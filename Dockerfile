FROM apache/airflow:2.10.0
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY init_db.py /init_db.py
ENTRYPOINT ["python", "/init_db.py"]