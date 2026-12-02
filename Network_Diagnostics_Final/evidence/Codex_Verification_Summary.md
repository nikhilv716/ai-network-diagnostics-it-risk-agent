# Interactive Codex verification — reported December 2, 2026

Source: verification response supplied by the project student after uploading the final ZIP to Codex. This is a summary of that response, not the raw command transcript. The separate raw archive reported by Codex was not supplied with this submission; original automated logs and per-sample JSON remain in `final_retest/`.

- All six unit tests and five live lab scenarios passed. Codex inspected 22 files, including the hidden `.agents` directory, README and skill.
- Environment: Cloud Linux, Python 3.12.14, Node.js 24.22.3, curl 8.14.1 and iproute2 6.15.0. Windows/WSL was not verified.
- Healthy diagnostic: DNS returned 127.0.0.1; curl returned HTTP 200 and `{"status":"ok","service":"order-entry"}`; `ss` confirmed 127.0.0.1:8765. All three commands exited 0.
- Stopped HTTP: DNS still resolved; curl exit 7 and `http_code=000`; no listener. Degraded HTTP 200 body was flagged by the analyzer.

| Condition | Median TCP (ms) | Median HTTP total (ms) | HTTP p95 (ms) | Result |
|---|---:|---:|---:|---|
| Healthy baseline | 0.230 | 0.940 | 2.062 | 10 healthy responses |
| Injected 200 ms delay | 0.296 | 201.676 | 203.266 | elevated_response_latency |
| Recovery | 0.240 | 0.974 | 2.012 | No flags |

Ten samples per condition, threshold 50 ms. All ten stopped-condition requests failed in the harness, so response latency was unassessable. The reported archive path was `/workspace/work/network-verification/networking-verification-evidence.tar.gz` in Codex's separate workspace. The report states checksums confirmed the extracted project and previous evidence were unchanged. No external network or real order acceptance was tested.
