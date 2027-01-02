# Current Parser

Airflow загружает [курсы ЦБ](https://www.cbr-xml-daily.ru/daily_json.js) в PostgreSQL и сохраняет CSV. Grafana показывает курс за единицу валюты и изменение к предыдущей публикации.

~~~sh
cp .env.example .env
docker compose up -d --build
docker compose run --rm airflow-scheduler python -m scripts.currency_parser
docker compose run --rm -e CURRENCY_TEST_DB=currency airflow-scheduler python -m unittest discover -s tests
~~~

В Linux укажите AIRFLOW_UID равным результату id -u владельца data/. Для существующего тома сохраните пароль БД. Настройки рассчитаны на локальный стенд. Выбирайте пароль БД без спецсимволов URL.

[Airflow](http://localhost:8085) · [Grafana](http://localhost:3005) · [Prometheus](http://localhost:9095) · [Методика](docs/pipeline.md)

DAG находится в airflow/scripts/, Python-код в scripts/, DDL в db/init/, настройки графиков и мониторинга во frontend/. Инициализация БД выполняется одним сервисом airflow-init. Доступ Promtail к Docker используется для чтения журналов на доверенном стенде.
