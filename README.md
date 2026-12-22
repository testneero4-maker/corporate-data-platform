# Corporate Data Platform

Учебный проект по дисциплине «Современные технологии разработки программного обеспечения». Автор — Росликов Владимир Андреевич, ЭУ-212.

Приложение и Grafana читают сведения об организациях из PostgreSQL. Apache Airflow формирует отчёт по городам и загружает CSV в объектное хранилище RustFS. Для анализа данных используются DuckDB и NetworkX.

## Практические работы 13 и 14

| Работа | Реализация | Результат |
|---|---|---|
| 13. Панель в Grafana | [Источник PostgreSQL](grafana/provisioning/datasources/postgres.yaml) · [Автозагрузка](grafana/provisioning/dashboards/overview.yaml) · [JSON панели](grafana/dashboards/corporate-overview.json) | [Проверка восьми запросов и обновления](docs/monitoring.md) |
| 14. Мониторинг сервисов | [Compose и healthcheck](compose.yaml) · [Скрипт Python](scripts/check_services.py) · [Диагностика](docs/service-monitoring.md) | [Отчёт об инциденте](monitoring/incident-report.md) · [JSON](monitoring/reports/service_status.json) |

## Запуск

Нужны Docker Compose v2 с Linux-контейнерами и Python 3.9 или новее. Для проверки панели достаточно запустить два сервиса. В корне проекта создайте файл `.env` по образцу [.env.example](.env.example). Задайте непустой пароль `GRAFANA_ADMIN_PASSWORD` для первого запуска. Не добавляйте `.env` в Git.

```sh
docker compose config -q
docker compose up -d --build db grafana
python scripts/check_dashboard.py
```

Откройте [Corporate Data Platform – Overview](http://localhost:3000/d/corporate-overview/overview) под именем `admin`. Grafana автоматически подключает PostgreSQL и загружает панель. При первом запуске [init.sql](database/init.sql) создаёт **5 организаций, 1275 сотрудников, 5 городов и 5 отраслей**. На снимке учебного стенда сохранены ещё две организации из предыдущих работ.

![Панель с данными семи организаций](docs/grafana-before.png)

Для практической работы 14 запустите все пять сервисов и дождитесь готовности Airflow.

```sh
docker compose up -d --build
docker compose ps -a
python scripts/check_services.py
```

Скрипт проверяет четыре сервиса из задания. Ожидаемый результат — 4 из 4, у PostgreSQL статус `healthy`. Приложение проверяется отдельно.

| Сервис | Адрес или команда |
|---|---|
| Приложение | [localhost:8000](http://localhost:8000) |
| Airflow | [localhost:8081](http://localhost:8081) |
| RustFS | [Консоль](http://localhost:9001/rustfs/console/), S3 API на порту 9000 |
| Grafana | [localhost:3000](http://localhost:3000) |
| PostgreSQL | `docker compose exec db pg_isready -U corporate_user -d corporate` |

Для просмотра журналов выполните `docker compose logs --tail=50`. Команда `docker compose down` останавливает проект с сохранением именованных томов. Конфигурация предназначена для локального учебного стенда.

## Kubernetes
Приложение может быть развернуто в локальном Kubernetes-кластере Docker Desktop.

Манифесты находятся в каталоге
```
kubernetes/
```
Основной Deployment:
```
corporate-data-deployment
```
PostgreSQL запускается отдельно через Docker Compose:
```
docker compose up -d db
```
Запуск Kubernetes-конфигурации:
```
kubectl apply -f kubernetes/deployment.yaml
```
Проверка:
```
kubectl get pods
```

## Архитектура платформы

### DuckDB
- Аналитический модуль корпоративной платформы.
- Позволяет выполнять SQL-запросы к данным CSV и объектам Data Lake, рассчитывать сводные показатели и формировать отчеты.

### NetworkX
- Графовый аналитический модуль корпоративной платформы.
- Используется для построения графовой модели организаций, городов и отраслей, анализа связей, центральности объектов и визуализации структуры сети.
