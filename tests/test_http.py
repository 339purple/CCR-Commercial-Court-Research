import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from types import SimpleNamespace
import server


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.previous_engine = server.Handler.engine
        server.Handler.engine = SimpleNamespace(status=lambda: {'cases':3}, search=lambda body: {'results':[]}, import_cases=lambda body: {}, brief=lambda body: {})
        cls.http = ThreadingHTTPServer(('127.0.0.1',0), server.Handler)
        cls.thread = threading.Thread(target=cls.http.serve_forever,daemon=True)
        cls.thread.start()
        cls.base = f'http://127.0.0.1:{cls.http.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()
        server.Handler.engine = cls.previous_engine

    def request(self, path, body=None, headers=None):
        request = urllib.request.Request(self.base+path, data=body, headers=headers or {})
        try:
            return urllib.request.urlopen(request)
        except urllib.error.HTTPError as error:
            return error

    def test_static_and_status(self):
        for path in ['/', '/app.js', '/app.css', '/api/status']:
            with self.request(path) as response:
                self.assertEqual(response.status,200)
                self.assertEqual(response.headers['X-Content-Type-Options'],'nosniff')
                self.assertGreater(len(response.read()),0)

    def test_no_file_disclosure(self):
        for path in ['/server.py','/data/corpus.json','/../README.md','/%2e%2e/README.md']:
            with self.request(path) as response:
                self.assertEqual(response.status,404)

    def test_rejects_dns_rebinding_host(self):
        with self.request('/api/status',headers={'Host':'attacker.example'}) as response:
            self.assertEqual(response.status,403)

    def test_valid_search_route(self):
        with self.request('/api/search',b'{"query":"test"}',{'Content-Type':'application/json','Origin':self.base}) as response:
            self.assertEqual(response.status,200)
            self.assertEqual(json.load(response),{'results':[]})

    def test_post_boundaries(self):
        cases = [
            (b'{}', {'Content-Type':'text/plain'},415),
            (b'{}', {'Content-Type':'application/json','Origin':'https://attacker.example'},403),
            (b'{bad', {'Content-Type':'application/json'},400),
            (b'[]', {'Content-Type':'application/json'},400),
            (b'', {'Content-Type':'application/json'},413),
        ]
        for body,headers,status in cases:
            with self.subTest(status=status), self.request('/api/search',body,headers) as response:
                self.assertEqual(response.status,status)
                self.assertIn('error',json.load(response))

if __name__ == '__main__':
    unittest.main()
