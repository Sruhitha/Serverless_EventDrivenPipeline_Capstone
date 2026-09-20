"""Run the controlled checkout-only O1 experiment matrix."""

import argparse
import csv
import hashlib
import json
import platform
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import psutil
import pymysql


ROOT = Path(__file__).resolve().parents[2]
BACKEND_PYTHON = ROOT / "backend" / ".venv" / "Scripts" / "python.exe"
LOCUST = ROOT / "backend" / ".venv" / "Scripts" / "locust.exe"
PREPARE = ROOT / "r1" / "load-tests" / "prepare_test_data.py"
LOCUSTFILE = ROOT / "r1" / "load-tests" / "locustfile.py"
RAW_DIR = ROOT / "r1" / "experiments" / "raw-data"
RESOURCE_DIR = ROOT / "r1" / "experiments" / "resource-data"
RESULT_DIR = ROOT / "r1" / "experiments" / "results"

DEFAULT_LEVELS = (10, 25, 50, 100)
RUNS_PER_LEVEL = 3
DURATION_SECONDS = 30
SPAWN_RATE_MULTIPLIER = 1


def load_db_config() -> dict[str, str]:
    sys.path.insert(0, str(ROOT / "backend" / "src"))
    from config import config

    return {
        "host": config["DB_HOST"],
        "port": int(config["DB_PORT"]),
        "user": config["DB_USERNAME"],
        "password": config["DB_PASSWORD"],
        "database": config["DB_NAME"],
    }


def file_hash(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in paths:
        digest.update(str(path.relative_to(ROOT)).encode())
        digest.update(path.read_bytes())
    return digest.hexdigest()


def mysql_snapshot(connection) -> dict[str, int | None]:
    with connection.cursor() as cursor:
        cursor.execute(
            "SHOW GLOBAL STATUS WHERE Variable_name IN "
            "('Threads_connected','Threads_running','Questions','Com_commit','Com_rollback')"
        )
        values = {row[0]: int(row[1]) for row in cursor.fetchall()}
    return {
        "mysql_threads_connected": values.get("Threads_connected"),
        "mysql_threads_running": values.get("Threads_running"),
        "mysql_questions": values.get("Questions"),
        "mysql_com_commit": values.get("Com_commit"),
        "mysql_com_rollback": values.get("Com_rollback"),
    }


def pool_snapshot(host: str) -> dict[str, int | str | None]:
    try:
        with urllib.request.urlopen(f"{host}/internal/diagnostics/pool", timeout=2) as response:
            return json.loads(response.read().decode("utf-8"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        return {
            "pool_size": None,
            "checked_in": None,
            "checked_out": None,
            "overflow": None,
            "pool_status": None,
        }


def monitor_resources(process: subprocess.Popen, output_path: Path, db_config: dict[str, str], host: str) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    locust_process = psutil.Process(process.pid)
    connection = None
    try:
        connection = pymysql.connect(**db_config, autocommit=True)
    except pymysql.MySQLError:
        connection = None

    psutil.cpu_percent(interval=None)
    previous_network = psutil.net_io_counters()
    with output_path.open("w", newline="", encoding="utf-8") as stream:
        fields = [
            "timestamp_utc", "elapsed_seconds", "machine_cpu_percent", "machine_memory_percent",
            "network_bytes_sent_delta", "network_bytes_recv_delta", "locust_process_rss_bytes",
            "mysql_threads_connected", "mysql_threads_running", "mysql_questions",
            "mysql_com_commit", "mysql_com_rollback", "pool_size", "pool_checked_in",
            "pool_checked_out", "pool_overflow", "pool_status",
        ]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        started = time.monotonic()
        while process.poll() is None:
            time.sleep(1)
            current_network = psutil.net_io_counters()
            row = {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "elapsed_seconds": round(time.monotonic() - started, 3),
                "machine_cpu_percent": psutil.cpu_percent(interval=None),
                "machine_memory_percent": psutil.virtual_memory().percent,
                "network_bytes_sent_delta": current_network.bytes_sent - previous_network.bytes_sent,
                "network_bytes_recv_delta": current_network.bytes_recv - previous_network.bytes_recv,
                "locust_process_rss_bytes": locust_process.memory_info().rss if process.poll() is None else 0,
            }
            previous_network = current_network
            if connection is not None:
                try:
                    row.update(mysql_snapshot(connection))
                except pymysql.MySQLError:
                    connection = None
            row.update({
                "pool_size": pool_data["pool_size"],
                "pool_checked_in": pool_data["checked_in"],
                "pool_checked_out": pool_data["checked_out"],
                "pool_overflow": pool_data["overflow"],
                "pool_status": pool_data["pool_status"],
            }) if (pool_data := pool_snapshot(host)) else None
            writer.writerow(row)
            stream.flush()
    if connection is not None:
        connection.close()


def run_once(
    users: int,
    run_number: int,
    host: str,
    password: str,
    product_id: int | None,
    duration_seconds: int,
    prefix: str,
    locustfile: Path,
) -> int:
    label = f"{prefix}_{users}users_run{run_number}"
    raw_prefix = RAW_DIR / label
    resource_path = RESOURCE_DIR / f"{label}.csv"
    metadata_path = RESULT_DIR / f"{label}.json"
    for path in (RAW_DIR, RESOURCE_DIR, RESULT_DIR):
        path.mkdir(parents=True, exist_ok=True)

    prepare_command = [str(BACKEND_PYTHON), str(PREPARE), "--users", str(users), "--password", password]
    if product_id is not None:
        prepare_command.extend(["--product-id", str(product_id)])
    subprocess.run(prepare_command, cwd=ROOT, check=True)

    locust_command = [
        str(LOCUST), "-f", str(locustfile), "--headless", "--users", str(users),
        "--spawn-rate", str(users * SPAWN_RATE_MULTIPLIER), "--run-time", f"{duration_seconds}s",
        "--host", host, "--csv", str(raw_prefix), "--only-summary",
    ]
    started_at = datetime.now(timezone.utc)
    process = subprocess.Popen(locust_command, cwd=ROOT)
    monitor_resources(process, resource_path, load_db_config(), host.rstrip("/"))
    return_code = process.wait()

    metadata = {
        "label": label,
        "started_at_utc": started_at.isoformat(),
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
        "users": users,
        "run_number": run_number,
        "duration_seconds": duration_seconds,
        "spawn_rate": users * SPAWN_RATE_MULTIPLIER,
        "host": host,
        "checkout_payload": {"payment_method": "cash"},
        "locust_return_code": return_code,
        "platform": platform.platform(),
        "python_version": platform.python_version(),
        "source_hash": file_hash([
            locustfile,
            PREPARE,
            ROOT / "backend" / "requirements.txt",
            ROOT / "backend" / "src" / "app.py",
            ROOT / "backend" / "src" / "database" / "__init__.py",
        ]),
        "resource_file": str(resource_path.relative_to(ROOT)),
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return return_code


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--levels", nargs="+", type=int, default=list(DEFAULT_LEVELS))
    parser.add_argument("--runs", type=int, default=RUNS_PER_LEVEL)
    parser.add_argument("--host", default="http://127.0.0.1:8000")
    parser.add_argument("--password", default="BenchmarkOnly123!")
    parser.add_argument("--product-id", type=int)
    parser.add_argument("--duration", type=int, default=DURATION_SECONDS)
    parser.add_argument("--prefix", default="O1")
    parser.add_argument("--locustfile", type=Path, default=LOCUSTFILE)
    args = parser.parse_args()
    if args.runs < 1 or args.duration < 1 or any(level < 1 for level in args.levels):
        parser.error("levels, runs, and duration must be positive")

    for users in args.levels:
        for run_number in range(1, args.runs + 1):
            return_code = run_once(
                users,
                run_number,
                args.host,
                args.password,
                args.product_id,
                args.duration,
                args.prefix,
                args.locustfile if args.locustfile.is_absolute() else ROOT / args.locustfile,
            )
            if return_code != 0:
                print(f"Stopping matrix after failed run: O1_{users}users_run{run_number}", file=sys.stderr)
                return return_code
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
