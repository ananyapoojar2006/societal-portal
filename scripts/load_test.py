import concurrent.futures
import statistics
import time
import urllib.request
URL = "http://127.0.0.1:8000/"
REQUESTS = 50
WORKERS = 10
def hit(_):
    start = time.perf_counter()
    with urllib.request.urlopen(URL) as response:
        response.read()
    return time.perf_counter() - start
with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
    times = list(pool.map(hit, range(REQUESTS)))
print(f"{REQUESTS} requests, {WORKERS} at a time")
print(f"average {statistics.mean(times) * 1000:.0f} ms, slowest {max(times) * 1000:.0f} ms")