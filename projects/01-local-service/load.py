"""Bounded loopback-only lab traffic; this is not a production benchmark tool."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import urlopen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--url', default='http://127.0.0.1:8080/work')
    parser.add_argument('--requests', type=int, default=100)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    parsed = urlsplit(args.url)
    if parsed.scheme != 'http' or parsed.hostname not in {'127.0.0.1', 'localhost', '::1'}:
        parser.error('this lab generator accepts only loopback HTTP URLs')
    if not 1 <= args.requests <= 5000 or not 1 <= args.workers <= 32:
        parser.error('use 1..5000 requests and 1..32 workers')
    def call(_):
        started = time.monotonic()
        try:
            with urlopen(args.url, timeout=5) as response:
                response.read()
                status = str(response.status)
        except HTTPError as error:
            status = str(error.code)
            error.close()
        except (URLError, TimeoutError, OSError):
            status = 'transport_error'
        return status, time.monotonic() - started
    started = time.monotonic()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(call, range(args.requests)))
    durations = sorted(duration for _, duration in results)
    print(json.dumps({'requests': len(results), 'status_counts': dict(Counter(s for s, _ in results)),
                      'elapsed_seconds': round(time.monotonic() - started, 3),
                      'p95_seconds': round(durations[max(0, (95 * len(durations) + 99) // 100 - 1)], 4),
                      'model': 'closed-loop; educational only'}, indent=2))


if __name__ == '__main__':
    main()
