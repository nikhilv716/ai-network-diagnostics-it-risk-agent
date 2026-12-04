# Submission check, December 3, 2026 (Houston)

## Native discovery

Codex CLI 0.172.0-alpha.2 was launched against the final project directory. Its app-server `skills/list` response returned the following fields for the project Skill. The path below is relative to that directory.

```json
{
  "name": "diagnose-order-entry",
  "path": ".agents/skills/diagnose-order-entry/SKILL.md",
  "scope": "repo",
  "enabled": true
}
```

This check demonstrates native discovery. The local CLI could not start a model turn in the review environment. The diagnostic observations below came from a separate tool-using Codex Work session that read the discovered Skill and executed its commands. The December 2 interactive results are documented separately in [the earlier summary](../Codex_Verification_Summary.md).

## Diagnostic run

During an initial attempt, the fixtures and the diagnostic shell ran in separate execution environments. DNS returned `ECONNREFUSED`, curl returned exit 7 and `000`, and the listener query returned no row. Those observations applied to the diagnostic shell's own loopback interface. For the corrected controlled run, the same shell hosted the DNS fixture, the HTTP fixture configured with `--health degraded --delay-ms 200`, and the tools. This was a known condition. The historical unseen case remains in the Milestone 2 evidence.

### DNS evidence

```text
$ node lab/query-dns.cjs
DNS server 127.0.0.1:15353 | query orders.test. IN A
orders.test. 30 IN A 127.0.0.1
exit_status=0
```

### TCP/HTTP evidence

```text
$ curl --noproxy '*' --connect-timeout 2 --max-time 5 --silent --show-error --include --resolve orders.test:8765:127.0.0.1 --write-out '\nhttp_code=%{http_code}\n' http://orders.test:8765/health
HTTP/1.0 200 OK
Server: BaseHTTP/0.6 Python/3.12.16
Date: Fri, 04 Dec 2026 04:55:12 GMT
Content-Type: application/json
Content-Length: 46

{"status":"degraded","service":"order-entry"}

http_code=200
exit_status=0
```

### Verification

```text
$ PROC_ROOT=/proc ss -4ltn 'sport = :8765'
State  Recv-Q Send-Q Local Address:Port Peer Address:Port
LISTEN 0      0          127.0.0.1:8765      0.0.0.0:*   
exit_status=0
```

### Performance

Codex Work directly executed `tools/latency_probe.py` with 10 samples and a fresh healthy baseline from the five-condition automated retest. Both JSON outputs are included here under portable filenames. With the combined fixture running, the equivalent command from the final project directory is:

```sh
python3 tools/latency_probe.py --samples 10 --baseline evidence/submission_check/baseline.json --output evidence/combined_repeat.json
```

| Measurement | Healthy baseline | Combined condition |
| --- | ---: | ---: |
| Median TCP connect | 0.298 ms | 0.309 ms |
| Median full HTTP response | 0.811 ms | 201.132 ms |
| HTTP p95 | 1.549 ms | 202.132 ms |
| Healthy bodies / completed requests | 10 / 10 | 0 / 10 |

The probe exited 0 and flagged both `nonhealthy_http_or_body` and `elevated_response_latency`. The response-time threshold was 50 ms. [Baseline samples](baseline.json) · [Combined-condition samples](combined.json)

### Conclusion and scope

The lab resolver returned the expected address, the TCP listener was present, and the endpoint answered the direct HTTP request. The service reported degraded health. The response-time increase occurred primarily after TCP connection establishment. The operator's 200 ms HTTP delay corroborates that interpretation. The order desk can report an impaired, slow health endpoint. Order acceptance remains unknown. A controlled transaction with an independently confirmed receipt would answer that separate question.
