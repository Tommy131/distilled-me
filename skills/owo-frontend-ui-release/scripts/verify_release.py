"""Read-only deployment verification: local artifacts, public files, and real routes."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from datetime import datetime, timezone
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_RESPONSE_BYTES = 32 * 1024 * 1024


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_path(value: object, *, route: bool = False) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError('Empty or non-string path')
    if any(c in value for c in '\\?#%') or any(ord(c) < 33 or ord(c) > 126 for c in value):
        raise ValueError('Path must be plain ASCII without query, escapes, or backslashes')
    if route:
        if not value.startswith('/') or value.startswith('//'):
            raise ValueError('Route must start with one slash')
        parts = value[1:].rstrip('/').split('/') if value != '/' else []
    else:
        if value.startswith('/') or value.endswith('/') or ':' in value:
            raise ValueError('File must be a relative POSIX path')
        parts = value.split('/')
    if any(part in ('', '.', '..') for part in parts):
        raise ValueError('Path traversal or empty segments are forbidden')
    return value


def validate_manifest(data: object) -> dict:
    if not isinstance(data, dict):
        raise ValueError('Manifest must be an object')
    if not isinstance(data.get('release'), str) or not data['release'].strip():
        raise ValueError('Manifest requires a release identifier')
    if not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', str(data.get('commit', ''))):
        raise ValueError('Manifest requires a full lowercase Git commit SHA')
    files, routes = data.get('files'), data.get('routes')
    if not isinstance(files, dict) or not files or not isinstance(routes, dict) or not routes:
        raise ValueError('Nonempty files and real routes are required')
    for name, digest in files.items():
        safe_path(name)
        if not isinstance(digest, str) or not re.fullmatch(r'[0-9a-f]{64}', digest):
            raise ValueError('Each file requires a lowercase SHA-256 digest')
    for route, target in routes.items():
        safe_path(route, route=True)
        if not isinstance(target, str) or target not in files:
            raise ValueError('Every route target must be a verified manifest file')
    return data


def validate_origin(value: str, allow_loopback_http: bool) -> str:
    parsed = urlsplit(value)
    if (not parsed.hostname or parsed.username is not None or parsed.password is not None
            or parsed.query or parsed.fragment or parsed.path not in ('', '/')
            or any(c.isspace() for c in value)):
        raise ValueError('Base URL must be an origin without credentials, query, or path')
    # Accessing port validates malformed port values before any requests.
    _ = parsed.port
    if parsed.scheme != 'https':
        if not (allow_loopback_http and parsed.scheme == 'http'
                and parsed.hostname in ('127.0.0.1', 'localhost', '::1')):
            raise ValueError('HTTPS required; HTTP is only allowed for explicit loopback tests')
    return value.rstrip('/')


class SameOriginRedirect(HTTPRedirectHandler):
    def __init__(self, origin: str):
        super().__init__()
        self.origin = urlsplit(origin)

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urlsplit(newurl)
        if (target.scheme, target.hostname, target.port) != (
                self.origin.scheme, self.origin.hostname, self.origin.port):
            raise ValueError('Cross-origin redirect rejected before following')
        if target.username is not None or target.password is not None or target.query or target.fragment:
            raise ValueError('Redirect credentials/query/fragment rejected')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def verify(manifest: dict, dist: Path, base_url: str, *, allow_loopback_http: bool = False) -> dict:
    manifest = validate_manifest(manifest)
    origin = validate_origin(base_url, allow_loopback_http)
    dist = dist.resolve(strict=True)
    if not dist.is_dir():
        raise ValueError('Build output must be a directory')
    report = {'release': manifest['release'], 'commit': manifest['commit'], 'origin': origin,
              'checked_at': datetime.now(timezone.utc).isoformat(), 'checks': [], 'ok': False}
    # Refuse any HTTP access if local build identity is inconsistent.
    for name, expected in manifest['files'].items():
        candidate = (dist / name).resolve(strict=True)
        if not candidate.is_relative_to(dist) or not candidate.is_file():
            raise ValueError('Artifact resolves outside the build directory or is not a file')
        if sha256(candidate.read_bytes()) != expected:
            raise ValueError('Local artifact digest mismatch: ' + name)
    opener = build_opener(SameOriginRedirect(origin))
    checks = [('file', '/' + name, name) for name in manifest['files']]
    checks += [('route', route, name) for route, name in manifest['routes'].items()]
    for kind, path, name in checks:
        result = {'kind': kind, 'path': path, 'expected_file': name, 'ok': False}
        try:
            request = Request(origin + path, method='GET', headers={
                'User-Agent': 'OwO-Release-Verification/1.0',
                'Cache-Control': 'no-cache', 'Accept-Encoding': 'identity'})
            with opener.open(request, timeout=20) as response:
                body = response.read(MAX_RESPONSE_BYTES + 1)
                if len(body) > MAX_RESPONSE_BYTES:
                    raise ValueError('Response exceeds verification size limit')
                result.update(status=response.status, final_url=response.url,
                              sha256=sha256(body), cache_control=response.headers.get('Cache-Control', ''),
                              content_type=response.headers.get('Content-Type', ''))
                if response.status != 200:
                    raise ValueError('Expected HTTP 200')
                if result['sha256'] != manifest['files'][name]:
                    raise ValueError('Public digest mismatch; check route mapping, source, and cache')
                if name.endswith('.html') and response.headers.get_content_type() != 'text/html':
                    raise ValueError('HTML served with unexpected Content-Type')
                result['ok'] = True
        except Exception as error:
            result['error'] = str(error)
        report['checks'].append(result)
    report['ok'] = all(check['ok'] for check in report['checks'])
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dist', type=Path, required=True, help='Exact locally verified build output')
    parser.add_argument('--manifest', type=Path, required=True, help='Release/commit/files/routes JSON')
    parser.add_argument('--base-url', required=True, help='Confirmed HTTPS origin; no credentials')
    parser.add_argument('--output', type=Path, required=True, help='New local JSON verification report')
    parser.add_argument('--allow-loopback-http', action='store_true', help='Local tests only')
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error('Output exists; use a new report path to preserve prior evidence')
    try:
        manifest = json.loads(args.manifest.read_text(encoding='utf-8-sig'))
        report = verify(manifest, args.dist, args.base_url,
                        allow_loopback_http=args.allow_loopback_http)
    except Exception as error:
        report = {'ok': False, 'error': str(error),
                  'checked_at': datetime.now(timezone.utc).isoformat()}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8') as output:
        json.dump(report, output, indent=2, ensure_ascii=False)
        output.write('\n')
    print(('PASS' if report['ok'] else 'FAIL') + ': ' + str(args.output))
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
