"""Behavior tests: temporary loopback server only; never access production."""
import copy
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch
from urllib.request import Request

from verify_release import SameOriginRedirect, main, sha256, validate_manifest, validate_origin, verify


class ReleaseVerificationTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.dist = self.root / 'dist'
        self.dist.mkdir()
        self.content = {'index.html': b'<html><script src="/assets/app.js"></script></html>',
                        'admin/index.html': b'<html>private shell</html>', 'assets/app.js': b'new build'}
        for name, data in self.content.items():
            path = self.dist / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.manifest = {'release': 'test', 'commit': 'a' * 40,
                         'files': {k: sha256(v) for k, v in self.content.items()},
                         'routes': {'/admin/': 'index.html', '/admin/index.html': 'admin/index.html'}}
        self.routes = {'/' + k: (200, v, 'text/html' if k.endswith('.html') else 'application/javascript')
                       for k, v in self.content.items()}
        self.routes['/admin/'] = (200, self.content['index.html'], 'text/html')
        self.requests = []
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                owner.requests.append((self.command, self.path))
                code, data, content_type = owner.routes.get(self.path, (404, b'missing', 'text/plain'))
                self.send_response(code)
                self.send_header('Content-Type', content_type)
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *_):
                pass

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.origin = 'http://127.0.0.1:' + str(self.server.server_port)

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def run_check(self):
        return verify(self.manifest, self.dist, self.origin, allow_loopback_http=True)

    def test_current_files_and_real_routes_pass_with_get_only(self):
        result = self.run_check()
        self.assertTrue(result['ok'])
        self.assertEqual(len(result['checks']), 5)
        self.assertEqual({method for method, _ in self.requests}, {'GET'})
        self.assertIn(('GET', '/admin/'), self.requests)

    def test_old_fallback_fails_even_when_all_file_urls_are_current(self):
        self.routes['/admin/'] = (200, b'<html>old root</html>', 'text/html')
        result = self.run_check()
        self.assertFalse(result['ok'])
        self.assertTrue(all(c['ok'] for c in result['checks'] if c['kind'] == 'file'))
        self.assertFalse(next(c for c in result['checks'] if c['path'] == '/admin/')['ok'])

    def test_old_asset_fails(self):
        self.routes['/assets/app.js'] = (200, b'old build', 'application/javascript')
        self.assertFalse(self.run_check()['ok'])

    def test_mismatched_local_artifact_prevents_all_network_access(self):
        (self.dist / 'index.html').write_bytes(b'dirty checkout')
        with self.assertRaisesRegex(ValueError, 'Local artifact'):
            self.run_check()
        self.assertEqual(self.requests, [])

    def test_manifest_requires_real_routes_and_known_targets(self):
        for routes in ({}, {'/admin/': 'missing.html'}):
            data = copy.deepcopy(self.manifest)
            data['routes'] = routes
            with self.assertRaises(ValueError):
                validate_manifest(data)

    def test_rejects_traversal_queries_and_credential_urls(self):
        for name in ('../private', '/absolute', 'a\\b', 'a/%2e%2e/b', 'a?token=secret', 'a//b'):
            data = copy.deepcopy(self.manifest)
            data['files'][name] = 'b' * 64
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate_manifest(data)
        for url in ('https://user:secret@example.com', 'https://example.com/?token=x',
                    'https://example.com/subpath', 'http://example.com'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                validate_origin(url, True)

    def test_loopback_http_requires_explicit_flag(self):
        with self.assertRaises(ValueError):
            validate_origin(self.origin, False)
        self.assertEqual(validate_origin(self.origin, True), self.origin)

    def test_cross_origin_redirect_rejected_before_following(self):
        handler = SameOriginRedirect('https://example.com')
        with self.assertRaisesRegex(ValueError, 'Cross-origin'):
            handler.redirect_request(Request('https://example.com/admin/'), None, 302, '', {},
                                     'https://other.example/admin/')

    def test_unknown_commit_or_digest_rejected(self):
        data = copy.deepcopy(self.manifest)
        data['commit'] = 'main'
        with self.assertRaises(ValueError):
            validate_manifest(data)
        data = copy.deepcopy(self.manifest)
        data['files']['index.html'] = 'invented'
        with self.assertRaises(ValueError):
            validate_manifest(data)

    def test_http_failure_and_bad_mime_fail(self):
        for response in ((403, b'denied', 'text/plain'),
                         (200, self.content['index.html'], 'text/plain')):
            self.routes['/admin/'] = response
            self.assertFalse(self.run_check()['ok'])

    def test_cli_writes_failure_report_and_returns_nonzero(self):
        manifest = self.root / 'manifest.json'
        manifest.write_text(json.dumps(self.manifest))
        self.routes['/admin/'] = (200, b'old', 'text/html')
        output = self.root / 'report.json'
        with redirect_stdout(StringIO()):
            code = main(['--dist', str(self.dist), '--manifest', str(manifest), '--base-url', self.origin,
                         '--output', str(output), '--allow-loopback-http'])
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(output.read_text())['ok'])

    def test_response_limit_fails_without_reading_unbounded_content(self):
        with patch('verify_release.MAX_RESPONSE_BYTES', 5):
            self.assertFalse(self.run_check()['ok'])

    def test_cli_rejects_invalid_json_without_network(self):
        manifest = self.root / 'broken.json'
        manifest.write_text('{broken')
        output = self.root / 'failure.json'
        with redirect_stdout(StringIO()):
            code = main(['--dist', str(self.dist), '--manifest', str(manifest),
                         '--base-url', self.origin, '--output', str(output), '--allow-loopback-http'])
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(output.read_text())['ok'])
        self.assertEqual(self.requests, [])

    def test_cli_preserves_previous_report(self):
        output = self.root / 'report.json'
        output.write_text('previous evidence')
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
            main(['--dist', str(self.dist), '--manifest', 'unused.json', '--base-url', self.origin,
                  '--output', str(output), '--allow-loopback-http'])
        self.assertEqual(output.read_text(), 'previous evidence')
        self.assertEqual(self.requests, [])


if __name__ == '__main__':
    unittest.main()
