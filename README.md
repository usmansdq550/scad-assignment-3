# Software Construction and Development — Assignment 3

Q3 compares two ways to confirm a LibSeat booking. Q4 compares polling with server-sent events (SSE) for CampusEats. Each folder has a FastAPI app in `main.py` and a load test in `locustfile.py`.

## Setup

Tested with Python 3.12. Open Command Prompt in the folder containing this README. On Windows, run these commands.

```bat
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

On macOS or Linux, run these instead.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run all ten tests

Leave port 8000 free. The script starts and stops the server for each run. It takes about seven minutes and writes a Locust HTML report and CSV files for each run in `results/`. Move previous reports elsewhere if you want to keep them.

```sh
python run_tests.py
```

If Locust flags a failure, the script continues with the other tests and lists the affected runs at the end. Check the failure CSV for details.

## Try an endpoint

Start one app at a time from the project folder. Open [Swagger UI](http://127.0.0.1:8000/docs) when the server is running. Stop it with Ctrl+C before switching apps.

### Q3 — LibSeat

```sh
python -m uvicorn main:app --app-dir Q3
```

Use this request body for either POST endpoint.

```json
{"student_id": 24, "seat_no": 8}
```

- `/v1/bookings` waits 300 ms, logs the confirmation and returns `{"status":"confirmed"}`.
- `/v2/bookings` adds the request to a Python queue and returns `{"status":"received"}`. One worker handles the confirmations in order.

This experiment times the two response paths. It uses synthetic seat numbers and has no database, authentication or duplicate-seat protection. Restarting the app clears pending jobs.

### Q4 — CampusEats

```sh
python -m uvicorn main:app --app-dir Q4
```

Open [order 8](http://127.0.0.1:8000/status?order_id=8) to see its current state. To watch changes as they happen, use a second terminal.

```sh
curl -N "http://127.0.0.1:8000/stream?order_id=8"
```

In Windows PowerShell use `curl.exe`. All 50 order IDs start at received, move to cooking and ready at five-second intervals, then start a new cycle. The simulation runs in one server process.

## Run just one load test

Start the app as above. Activate the same virtual environment in a second terminal in the project folder and use the matching command.

```sh
python -m locust -f Q3/locustfile.py --headless -H http://127.0.0.1:8000 -u 100 -r 20 -t 40s --reset-stats --html direct.html DirectBooking
python -m locust -f Q3/locustfile.py --headless -H http://127.0.0.1:8000 -u 100 -r 20 -t 40s --reset-stats --html queued.html QueuedBooking
python -m locust -f Q4/locustfile.py --headless -H http://127.0.0.1:8000 -u 50 -r 20 -t 40s --html polling.html Polling
python -m locust -f Q4/locustfile.py --headless -H http://127.0.0.1:8000 -u 50 -r 20 -t 40s --html streaming.html Streaming
```

Change only `-u` to repeat a variant at another user count. Keep the class name at the end so Locust runs a single variant. Restart the app between measurements.

| Test | Users | How to read the report |
|---|---|---|
| Q3 | 100, 200 | Compare the POST 95th percentile with 1,000 ms. The queued time ends at acknowledgement. |
| Q4 | 50, 100, 200 | Count GETs as HTTP requests. Use the UPDATE row to measure the delay from a server change to the client seeing it. Check the maximum and failures against 3,000 ms. |

Each run lasts 40 seconds including ramp-up at 20 users per second. Q3 users wait 2–5 seconds between attempts. Statistics reset at full load in Q3. Q4 includes ramp-up to count stream openings. Polling starts a request every two seconds. Each streaming client keeps one connection open.

Q4 ignores the initial snapshot and unchanged responses. It flags a skipped version or an update over three seconds. GET and UPDATE have different meanings, so the combined Locust row cannot be used to judge freshness. Run the client and server on the same machine for a shared clock.

AI assistance for Q3 and Q4 — ChatGPT, Codex (GPT-6).
