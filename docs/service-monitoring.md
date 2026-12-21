# Технический мониторинг

Выполните из корня проекта с настроенным Docker Compose и локальным .env (см. [Grafana](monitoring.md)).

```sh
docker compose config -q
docker compose ps -a
docker stats --no-stream
docker compose exec -T db pg_isready -U corporate_user -d corporate
docker compose exec -T db psql -U corporate_user -d corporate -c "SELECT COUNT(*) FROM companies"
python scripts/check_services.py
```

Скрипт на Python 3 опрашивает через Docker Inspect четыре компонента — db, airflow, rustfs и grafana. Снимок [service_status.json](../monitoring/reports/service_status.json) перезаписывается при запуске. Счётчик учитывает running независимо от health. Отдельное веб-приложение app проверяется на порту 8000.

PostgreSQL проверяется каждые 10 с с тайм-аутом 5 с, стартовым периодом 20 с и порогом 5 неудач подряд. pg_isready проверяет приём подключений. Наличие таблицы и права чтения проверяет запрос SQL.

Откройте в браузере localhost на портах 8081 (Airflow), 9001 (RustFS) и 3000 (Grafana). Для RustFS обычный запрос curl без авторизации к корню может попасть в S3 API. Проверяйте HTML-консоль отдельно.

## Журналы в PowerShell

```powershell
docker compose logs --tail=50 db airflow rustfs grafana
docker compose logs --since=15m --timestamps | Select-String '\b(ERROR|WARN|WARNING|failed|exception|FATAL|PANIC)\b'
docker compose logs -f grafana
```

Для проверки загрузки отчёта откройте журнал задачи upload_to_rustfs в последнем запуске corporate_etl. Сопоставьте время предупреждений с итогом задачи и доступностью хранилища.

[Остановка и восстановление Grafana](../monitoring/incident-report.md)
