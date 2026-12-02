import unittest
from tools.latency_probe import compare, summarize

def row(ms=1, status=200, health='ok', error=None):
    return {'tcp_ms': .1 if ms is not None else None, 'headers_ms': ms,
            'total_ms': ms, 'http_status': status, 'health': health, 'error': error}

class TestLatency(unittest.TestCase):
    def test_normal(self):
        self.assertEqual(compare([row()]*5, [row()]*5)['flags'], [])
    def test_slow(self):
        self.assertIn('elevated_response_latency', compare([row(200)]*5, [row()]*5)['flags'])
    def test_degraded(self):
        self.assertIn('nonhealthy_http_or_body', compare([row(health='degraded')]*5, [row()]*5)['flags'])
    def test_refusal(self):
        result = compare([row(None,None,None,'refused')]*5, [row()]*5)
        self.assertEqual(result['flags'], ['request_errors'])
        self.assertFalse(result['latency_assessable'])
    def test_baseline(self):
        with self.assertRaises(ValueError):
            compare([row()]*5, [row(health='degraded')]*5)
    def test_percentile(self):
        self.assertEqual(summarize([row(i) for i in range(1,21)])['p95_total_ms'], 19)

if __name__ == '__main__':
    unittest.main()
