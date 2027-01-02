FROM apache/airflow:2.10.5-python3.11
WORKDIR /opt/airflow
COPY --chown=airflow:root requirements.txt .
RUN pip install --no-cache-dir "apache-airflow==2.10.5" -r requirements.txt
COPY --chown=airflow:root scripts scripts
COPY --chown=airflow:root airflow/scripts dags
COPY --chown=airflow:root db db
COPY --chown=airflow:root tests tests
COPY --chown=airflow:root frontend/grafana/dashboards frontend/grafana/dashboards
ENV PYTHONPATH=/opt/airflow
