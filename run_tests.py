# Assignment 3 - Run the LibSeat and CampusEats load tests

import subprocess
import sys
from pathlib import Path
from time import sleep
from urllib.request import urlopen

folder = Path(__file__).resolve().parent
host = "http://127.0.0.1:8000"
tests = [
    ("Q3", "DirectBooking", [100, 200]),
    ("Q3", "QueuedBooking", [200, 100]),
    ("Q4", "Polling", [50, 100, 200]),
    ("Q4", "Streaming", [200, 100, 50])
]


def wait_for_server(server):
    for attempt in range(100):
        if server.poll() is not None:
            raise RuntimeError("Server stopped. Check port 8000.")
        try:
            with urlopen(host + "/openapi.json", timeout=1) as response:
                if response.status == 200:
                    return
        except OSError:
            sleep(0.1)
    raise RuntimeError("Server did not start")


def run_test(question: str, name: str, users: int) -> int:
    file = folder / "results" / f"{question}-{name}-{users}"
    print(f"Running {name} with {users} users", flush=True)
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", "8000", "--no-access-log"],
        cwd=folder / question, stdout=subprocess.DEVNULL
    )
    try:
        wait_for_server(server)
        command = [
            sys.executable, "-m", "locust", "-f", "locustfile.py", "--headless",
            "-H", host, "-u", str(users), "-r", "20", "-t", "40s",
            "--html", str(file) + ".html", "--csv", str(file)
        ]
        if question == "Q3":
            command.append("--reset-stats")
        result = subprocess.run(command + [name], cwd=folder / question)
        return result.returncode
    finally:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    (folder / "results").mkdir(exist_ok=True)
    failed = []
    for question, name, counts in tests:
        for users in counts:
            if run_test(question, name, users) != 0:
                failed.append(f"{name} at {users} users")

    print("Reports saved in the results folder.")
    if failed:
        print("Check these tests:", ", ".join(failed))
        sys.exit(1)
