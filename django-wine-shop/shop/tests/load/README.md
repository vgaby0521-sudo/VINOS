Load testing tools for the Django Wine Shop

Files in this folder:
- `locustfile.py` — Locust test plan (interactive web UI at http://localhost:8089).
- `simple_aio_load.py` — Lightweight asyncio/aiohttp load script that runs from the CLI.
- `monitor_local.py` — Simple local machine CPU/memory sampler (requires psutil).

Quick start (PowerShell)

1) From project root, activate your virtualenv:

   .\env\Scripts\Activate.ps1

2) Install optional dependencies:

   pip install locust aiohttp psutil

3) Run the simple asyncio load script (no web UI):

   python shop/tests/load/simple_aio_load.py --concurrency 50 --duration 30 --include-posts

   - `--concurrency` number of concurrent workers (try 20, 50, 100 to find saturation)
   - `--duration` seconds to run
   - `--include-posts` will enable POSTs to `/login/` and `/checkout/` to exercise DB-backed flows

4) Run Locust (recommended for interactive control):

   cd django-wine-shop
   locust -f shop/tests/load/locustfile.py --host=http://127.0.0.1:8000

   Then open http://localhost:8089 and start the test. Increase users to 50 or 100 to probe saturation.

5) Monitor server resources while the test runs:

   - On the same host you can run the included monitor:

       python shop/tests/load/monitor_local.py --duration 60 --interval 1 --output monitor.csv

     This writes `monitor.csv` with timestamped CPU and memory samples.

   - For remote servers, use monitoring tools (top, htop, Windows Performance Monitor, Grafana, etc.) and collect CPU, memory, disk I/O and network metrics.

Recommendations
- Start small (10-20 users) and gradually increase concurrency to 50 or 100 to find the saturation point.
- Include heavier routes in the mix: `POST /checkout/`, `POST /login/` and pages that trigger DB writes or heavy queries.
- Run the monitor concurrently to correlate latency spikes or error rates with CPU/memory usage.

If you want, I can also:
- Add automatic CSV/JSON export of request metrics from the aio script
- Integrate simple server-side profiling hooks
- Create a PowerShell wrapper that launches monitor and load test in parallel and collects results
