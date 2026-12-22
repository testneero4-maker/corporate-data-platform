"""Проверка панели Grafana через API. Пароль берётся из окружения или .env."""
import base64
import json
import os
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


def get_password():
    password = os.getenv("GRAFANA_ADMIN_PASSWORD")
    if password:
        return password
    path = Path(__file__).resolve().parents[1] / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("GRAFANA_ADMIN_PASSWORD="):
                return line.partition("=")[2].strip().strip("\"'")
    raise SystemExit("Set GRAFANA_ADMIN_PASSWORD")


def main():
    auth = base64.b64encode(("admin:" + get_password()).encode()).decode()

    def api(path, body=None):
        request = Request(
            "http://127.0.0.1:3000/api/" + path,
            data=json.dumps(body).encode() if body else None,
            headers={"Authorization": "Basic " + auth, "Content-Type": "application/json"},
        )
        with urlopen(request, timeout=10) as response:
            return json.load(response)

    for attempt in range(30):
        try:
            dashboard = api("dashboards/uid/corporate-overview")["dashboard"]
            break
        except (URLError, ConnectionError, TimeoutError):
            if attempt == 29:
                raise
            time.sleep(2)

    if len(dashboard["panels"]) != 8 or dashboard["refresh"] != "30s":
        raise SystemExit("Expected 8 panels and 30s refresh")
    health = api("datasources/uid/corporate-pg/health")
    if health["status"] != "OK":
        raise SystemExit(health["message"])
    print(dashboard["title"], "|", dashboard["refresh"], "|", health["message"])
    for panel in dashboard["panels"]:
        query = panel["targets"][0]
        if query["datasource"]["uid"] != "corporate-pg":
            raise SystemExit("Unexpected data source")
        result = api("ds/query", {"queries": [query]})["results"][query["refId"]]
        if result.get("error") or not result.get("frames"):
            raise SystemExit("Query failed: " + panel["title"])
        values = result["frames"][0]["data"]["values"]
        if not values or not values[0]:
            raise SystemExit("No data: " + panel["title"])
        summary = values[0][0] if panel["type"] == "stat" else f"{len(values[0])} строк"
        print(panel["title"], "|", summary)


if __name__ == "__main__":
    main()
