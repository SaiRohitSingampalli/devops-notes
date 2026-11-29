"""Small dependency-free teaching service. Not a production HTTP server."""
from collections import Counter
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import signal
import threading
import time
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Config:
    fail_every: int = 0
    latency_ms: int = 0

    def __post_init__(self):
        if not 0 <= self.fail_every <= 1_000_000:
            raise ValueError('FAIL_EVERY must be between 0 and 1000000')
        if not 0 <= self.latency_ms <= 2000:
            raise ValueError('LATENCY_MS must be between 0 and 2000')

    @classmethod
    def from_env(cls):
        return cls(int(os.getenv('FAIL_EVERY', '0')), int(os.getenv('LATENCY_MS', '0')))


class Server(ThreadingHTTPServer):
    daemon_threads = False
    block_on_close = True

    def __init__(self, address, config, quiet=False):
        super().__init__(address, Handler)
        self.config = config
        self.quiet = quiet
        self.lock = threading.Lock()
        self.work_count = 0
        self.counts = Counter({('/work', '200'): 0, ('/work', '503'): 0})


class Handler(BaseHTTPRequestHandler):
    server_version = 'FieldGuide/1.0'

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def log_message(self, *_args):
        pass

    def do_GET(self):
        started = time.monotonic()
        route = urlsplit(self.path).path
        known = {'/', '/healthz', '/readyz', '/work', '/metrics'}
        label = route if route in known else 'other'
        status = 200
        media_type = 'application/json'
        if route == '/metrics':
            media_type = 'text/plain; version=0.0.4; charset=utf-8'
            with self.server.lock:
                items = sorted(self.server.counts.items())
            lines = ['# HELP field_guide_requests_total Completed application responses.',
                     '# TYPE field_guide_requests_total counter']
            for (path, code), count in items:
                lines.append(f'field_guide_requests_total{{route="{path}",status="{code}"}} {count}')
            body = ('\n'.join(lines) + '\n').encode()
        else:
            if route == '/work':
                with self.server.lock:
                    self.server.work_count += 1
                    number = self.server.work_count
                time.sleep(self.server.config.latency_ms / 1000)
                if self.server.config.fail_every and number % self.server.config.fail_every == 0:
                    status = 503
                result = {'ok': status == 200, 'request_number': number}
            elif route in {'/healthz', '/readyz'}:
                result = {'ok': True}
            elif route == '/':
                result = {'service': 'field-guide', 'version': '1.0', 'teaching_example': True}
            else:
                status, result = 404, {'error': 'not_found'}
            body = json.dumps(result).encode()
            with self.server.lock:
                self.server.counts[(label, str(status))] += 1
        try:
            self.send_response(status)
            self.send_header('Content-Type', media_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass
        if not self.server.quiet:
            print(json.dumps({'event': 'request', 'route': label, 'status': status,
                              'duration_ms': round((time.monotonic() - started) * 1000, 3)}), flush=True)


def main():
    config = Config.from_env()
    host = os.getenv('BIND', '127.0.0.1')
    port = int(os.getenv('PORT', '8080'))
    if not 1 <= port <= 65535:
        raise ValueError('PORT must be between 1 and 65535')
    server = Server((host, port), config)
    def stop(_signum, _frame):
        threading.Thread(target=server.shutdown, daemon=True).start()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print(json.dumps({'event': 'started', 'bind': host, 'port': port}), flush=True)
    try:
        server.serve_forever(poll_interval=0.1)
    finally:
        server.server_close()
        print(json.dumps({'event': 'stopped'}), flush=True)


if __name__ == '__main__':
    main()
