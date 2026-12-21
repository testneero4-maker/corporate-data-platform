"""Снимок состояния четырёх компонентов учебной платформы."""
import json
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ("db", "airflow", "rustfs", "grafana")


def docker(*args):
    return subprocess.run(
        ["docker", *args], cwd=ROOT, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=20, check=True
    ).stdout.strip()


def check_service(service):
    result = {"service": service, "status": "not_created", "health": "unknown"}
    try:
        container = docker("compose", "ps", "-a", "-q", service)
        if container:
            state = json.loads(docker("inspect", "--format", "{{json .State}}", container))
            result.update(status=state["Status"],
                          health=state.get("Health", {}).get("Status", "not_configured"))
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
        result.update(status="error", details=str(error))
    return result


def main():
    results = [check_service(name) for name in SERVICES]
    running = sum(item["status"] == "running" for item in results)
    report = {
        "checked_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "services": results,
        "running_count": running,
        "total": len(results),
    }
    path = ROOT / "monitoring/reports/service_status.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for item in results:
        print(item["service"], "|", item["status"], "|", item["health"])
    print(f"Работающих сервисов: {running} из {len(results)}")


if __name__ == "__main__":
    main()
