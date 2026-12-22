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

Скрипт на Python 3 опрашивает через Docker Inspect четыре компонента - db, airflow, rustfs и grafana. Снимок [service_status.json](../monitoring/reports/service_status.json) перезаписывается при запуске. Счётчик учитывает running независимо от health. Отдельное веб-приложение app проверяется на порту 8000.

PostgreSQL проверяется каждые 10 с с тайм-аутом 5 с, стартовым периодом 20 с и порогом 5 неудач подряд. pg_isready проверяет приём подключений. Наличие таблицы и права чтения проверяет запрос SQL. В процессе запуска контейнер уже может быть running, пока PostgreSQL ещё не принимает подключения. Сам по себе статус unhealthy не вызывает перезапуск контейнера в Docker Compose.

Откройте в браузере localhost на портах 8081 (Airflow), 9001 (RustFS) и 3000 (Grafana). Для RustFS обычный запрос curl без авторизации к корню может попасть в S3 API. Проверяйте HTML-консоль отдельно.

## Журналы в PowerShell

```powershell
docker compose logs --tail=50 db airflow rustfs grafana
docker compose logs --since=15m --timestamps | Select-String '\b(ERROR|WARN|WARNING|failed|exception|FATAL|PANIC)\b'
docker compose logs -f grafana
```

Для проверки загрузки отчёта откройте журнал задачи upload_to_rustfs в последнем запуске corporate_etl. Сопоставьте время предупреждений с итогом задачи и доступностью хранилища.

[Остановка и восстановление Grafana](../monitoring/incident-report.md)

## Результаты проверки 21 декабря 2026 года

| Сервис | Наблюдение | Проверка |
|---|---|---|
| PostgreSQL | ready to accept connections | healthy, запрос к companies вернул 7 строк |
| Airflow | Предыдущий SchedulerJob помечен как failed | Все четыре задачи последнего запуска corporate_etl завершены со статусом success |
| RustFS | Предупреждение о стандартном имени доступа | upload_to_rustfs записала corporate-processed/reports/companies_by_city.csv |
| Grafana | Пропущена ранее выполненная миграция | Панель открылась после повторного запуска |

В 17:54:44 UTC PostgreSQL сообщил о готовности принимать подключения. В журнале RustFS виден запуск хранилища, а путь записанного файла зафиксирован в журнале задачи Airflow upload_to_rustfs в 17:53:18 UTC. В журнале Grafana после запуска и установки плагинов появилась запись об открытии канала corporate-overview. Отдельные SQL-запросы в этом журнале не видны.

У Airflow на момент замера было 1,761 GiB памяти и 3,28 % CPU, у Grafana - 100,7 MiB и 0,11 % CPU. По одному замеру нельзя установить неисправность. Для вывода нужны динамика нагрузки, лимит памяти, сведения о перезапусках и ошибки приложения.

Для повторения инцидента на учебном стенде выполните команды по очереди. Сохраните копию JSON после каждого запуска скрипта, если нужно сравнить результаты.

```sh
python scripts/check_services.py
docker compose stop grafana
python scripts/check_services.py
docker compose exec -T db psql -U corporate_user -d corporate -c "SELECT COUNT(*) FROM companies"
docker compose start grafana
python scripts/check_dashboard.py
python scripts/check_services.py
```
