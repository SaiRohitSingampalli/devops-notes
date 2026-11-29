import concurrent.futures
import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen
from app import Config, Server


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.server = Server(('127.0.0.1', 0), Config(fail_every=2), quiet=True)
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.01})
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.assertFalse(self.thread.is_alive())

    def get(self, path):
        try:
            response = urlopen(self.base + path, timeout=3)
        except HTTPError as error:
            response = error
        with response:
            return response.status, response.read().decode(), response.headers

    def test_health_and_readiness(self):
        for route in ['/healthz', '/readyz']:
            code, body, _ = self.get(route)
            self.assertEqual(code, 200)
            self.assertEqual(json.loads(body), {'ok': True})

    def test_root_identifies_teaching_service(self):
        code, body, _ = self.get('/')
        self.assertEqual(code, 200)
        self.assertTrue(json.loads(body)['teaching_example'])

    def test_deterministic_failure_and_query_routing(self):
        self.assertEqual(self.get('/work?value=ignored')[0], 200)
        self.assertEqual(self.get('/work')[0], 503)
        self.assertEqual(self.get('/work')[0], 200)

    def test_metrics_have_zero_series_and_exclude_scrapes(self):
        _, first, _ = self.get('/metrics')
        _, second, headers = self.get('/metrics')
        self.assertEqual(first, second)
        self.assertIn('route="/work",status="503"} 0', first)
        self.assertIn('text/plain', headers['Content-Type'])

    def test_metrics_count_real_work(self):
        self.get('/work')
        self.get('/work')
        _, text, _ = self.get('/metrics')
        self.assertIn('route="/work",status="200"} 1', text)
        self.assertIn('route="/work",status="503"} 1', text)

    def test_unknown_paths_do_not_create_unbounded_labels(self):
        self.assertEqual(self.get('/customer-secret-123')[0], 404)
        _, text, _ = self.get('/metrics')
        self.assertIn('route="other",status="404"} 1', text)
        self.assertNotIn('customer-secret', text)

    def test_parallel_requests_are_counted_once(self):
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda _: self.get('/work')[0], range(20)))
        self.assertEqual(results.count(200), 10)
        self.assertEqual(results.count(503), 10)
        _, text, _ = self.get('/metrics')
        self.assertIn('route="/work",status="200"} 10', text)

    def test_invalid_fault_configuration_is_rejected(self):
        for args in [{'fail_every': -1}, {'latency_ms': -1}, {'latency_ms': 2001}]:
            with self.assertRaises(ValueError):
                Config(**args)


if __name__ == '__main__':
    unittest.main()
