"""Measure and compare TCP and HTTP response times in the authorized local lab."""
import argparse
import http.client
import json
import math
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

TARGET = 'http://orders.test:8765/health (explicit loopback mapping)'

def probe():
    conn = http.client.HTTPConnection('127.0.0.1', 8765, timeout=3)
    start = time.perf_counter()
    row = {'tcp_ms': None, 'headers_ms': None, 'total_ms': None,
           'http_status': None, 'health': None, 'error': None}
    try:
        conn.connect()
        row['tcp_ms'] = (time.perf_counter() - start) * 1000
        conn.request('GET', '/health', headers={'Host': 'orders.test:8765'})
        response = conn.getresponse()
        row['headers_ms'] = (time.perf_counter() - start) * 1000
        row['http_status'] = response.status
        body = response.read(65537)
        row['total_ms'] = (time.perf_counter() - start) * 1000
        if len(body) > 65536:
            raise ValueError('response body exceeds 64 KiB')
        payload = json.loads(body)
        if not isinstance(payload, dict):
            raise ValueError('health body is not an object')
        row['health'] = payload.get('status')
    except (OSError, http.client.HTTPException, ValueError) as exc:
        row['error'] = f'{type(exc).__name__}: {exc}'
    finally:
        conn.close()
    return row

def healthy(row):
    return row['error'] is None and row['http_status'] == 200 and row['health'] == 'ok'

def summarize(rows):
    completed = [r for r in rows if r['error'] is None and r['total_ms'] is not None]
    values = sorted(r['total_ms'] for r in completed)
    tcp = [r['tcp_ms'] for r in completed if r['tcp_ms'] is not None]
    return {'samples': len(rows), 'completed': len(completed),
            'healthy': sum(healthy(r) for r in rows),
            'errors': sum(r['error'] is not None for r in rows),
            'nonhealthy_responses': sum(r['error'] is None and not healthy(r) for r in rows),
            'median_tcp_ms': statistics.median(tcp) if tcp else None,
            'median_total_ms': statistics.median(values) if values else None,
            'p95_total_ms': values[math.ceil(.95 * len(values)) - 1] if values else None}

def compare(rows, baseline):
    current = summarize(rows)
    ref = summarize(baseline)
    if len(baseline) < 5 or ref['healthy'] != len(baseline):
        raise ValueError('baseline must contain at least five healthy samples')
    if any(not isinstance(r['total_ms'], (int, float)) or not math.isfinite(r['total_ms']) or r['total_ms'] < 0 for r in baseline):
        raise ValueError('invalid baseline timing')
    threshold = max(50.0, 3 * ref['median_total_ms'])
    flags = []
    if current['errors']:
        flags.append('request_errors')
    if current['nonhealthy_responses']:
        flags.append('nonhealthy_http_or_body')
    if current['completed'] >= 3 and current['median_total_ms'] > threshold:
        flags.append('elevated_response_latency')
    return {'baseline_median_ms': ref['median_total_ms'], 'threshold_ms': threshold,
            'flags': flags, 'latency_assessable': current['completed'] >= 3,
            'note': 'Loopback application response time, not WAN RTT or packet loss; DNS bypassed.'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--samples', type=int, default=10, choices=range(5, 31), metavar='5..30')
    p.add_argument('--baseline', type=Path)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    baseline = None
    if args.baseline:
        saved = json.loads(args.baseline.read_text())
        if saved['target'] != TARGET:
            p.error('baseline target does not match')
        baseline = saved['measurements']
    rows = []
    for i in range(args.samples):
        rows.append(probe())
        if i + 1 < args.samples:
            time.sleep(.05)
    result = {'target': TARGET, 'utc': datetime.now(timezone.utc).isoformat(),
              'measurements': rows, 'summary': summarize(rows),
              'comparison': compare(rows, baseline) if baseline is not None else None}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    print(json.dumps(result, indent=2, allow_nan=False))

if __name__ == '__main__':
    main()
