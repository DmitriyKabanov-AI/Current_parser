Структура проекта
Current-parser/
├── dags/
│   └── currency_parser_dag.py      # DAG Airflow (ежедневный запуск в 12:00 UTC)
├── scripts/
│   └── currency_parser.py          # Основной скрипт парсинга API ЦБ РФ
├
├── data/                           # Монтируемая папка для CSV и логов (создаётся автоматически)
├── docker-compose.yml              # Оркестрация 7 сервисов
├── Dockerfile                      # Сборка кастомного образа Airflow
├── requirements.txt                # Python-зависимости
├── loki-config.yaml                # Конфигурация Loki
├── promtail-config.yaml            # Конфигурация Promtail (сбор логов из Docker)
└── prometheus.yml                  # Конфигурация Prometheus (метрики)

Используемые технологии
Сервис	Версия	Назначение
PostgreSQL	13	Хранение курсов валют (таблица currency_rates) и метаданных Airflow
Apache Airflow	2.10.0	Оркестрация – запуск DAG по расписанию
Grafana	latest	Визуализация данных: графики курсов, дашборды, логи
Prometheus	latest	Сбор метрик (мониторинг)
Loki	2.8.0	Агрегация логов
Promtail	latest	Агент сбора логов из Docker-контейнеров
Python	3.12	Скрипты с requests, pandas, sqlalchemy, psycopg2

Доступ к сервисам (локальные порты)
Сервис	URL	Логин / Пароль
Airflow UI	http://localhost:8085	admin / admin
Grafana	http://localhost:3005	admin / admin
Prometheus	http://localhost:9095	–
Loki API	http://localhost:3101 (внешний)	–
PostgreSQL	localhost:5438 (внешний)	airflow / airflow
Внутри Docker-сети используются стандартные порты (5432, 8080, 3000, 9090, 3100)

Как запустить проект
docker-compose build --no-cache
docker-compose up -d
