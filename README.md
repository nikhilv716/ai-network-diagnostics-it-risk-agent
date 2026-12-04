# AI-Powered Network Diagnostics & IT Risk Assessment Agent

University of Houston | Computer Information Systems | Nikhil Varghese

A Codex-based networking agent that diagnoses a fictional order-entry service by gathering real DNS, TCP, HTTP and response-time evidence in a controlled, loopback-only lab.

The agent distinguishes service reachability, reported application health and performance rather than treating an HTTP 200 response as proof that a business service is working.

## Final Project

- [Project setup and documentation](Network_Diagnostics_Final/README.md)
- [Final Technical Report](Network_Diagnostics_Final/Final_Technical_Report.pdf)
- [Diagnostic Agent Skill](Network_Diagnostics_Final/.agents/skills/diagnose-order-entry/SKILL.md)
- [Custom Python Latency Analyzer](Network_Diagnostics_Final/tools/latency_probe.py)
- [Experimental Evidence](Network_Diagnostics_Final/evidence/)
- [Codex Verification Summary](Network_Diagnostics_Final/evidence/Codex_Verification_Summary.md)

## Experimental Results

| Scenario | DNS | TCP Listener | HTTP Result | Diagnosis |
| --- | --- | --- | --- | --- |
| Healthy baseline | Resolves | Present | 200 / ok | Healthy |
| Stopped HTTP service | Resolves | Absent | No response | Service unavailable |
| Degraded service | Resolves | Present | 200 / degraded | Application impairment |
| Injected 200 ms delay | Resolves | Present | 200 / ok | Performance anomaly |
| Service recovery | Resolves | Present | 200 / ok | Normal performance restored |

All six unit tests and five live lab scenarios passed during the final Codex verification.

## Custom Networking Tool

The Python latency analyzer collects repeated TCP and HTTP measurements, calculates median and 95th-percentile response times, identifies request failures, and detects performance anomalies against a healthy baseline.

### Final Codex Verification

| Condition | Median HTTP Response |
| --- | ---: |
| Healthy baseline | 0.940 ms |
| Injected delay | 201.676 ms |
| Recovery | 0.974 ms |

The delayed service continued returning HTTP 200 despite being approximately 215 times slower than the healthy baseline.

These figures are from the interactive Codex verification summary. Separate automated raw logs and individual measurements are included in the experimental evidence directory.

## Reproduce the Project

Requirements:

- Linux
- Python 3.9+
- Node.js
- curl
- iproute2 (ss)
- Codex

From the repository root:

```sh
cd Network_Diagnostics_Final
python3 -m unittest discover -s tests -v
python3 tests/run_lab.py evidence/my_retest
```

For an interactive diagnosis, start Codex inside `Network_Diagnostics_Final`, open `/skills`, and select `$diagnose-order-entry` in the prompt composer. Ask what the order desk can conclude from the current service state. The [interactive setup](Network_Diagnostics_Final/README.md#start-the-fixtures-and-select-the-skill-in-codex) explains how to start the fixtures, select the Skill, and verify the resulting tool calls.

## Project History

- [Milestone 1](Nikhil_Varghese_Milestone_1/) — Networking knowledge, initial skill development and diagnostic testing.
- [Milestone 2](Nikhil_Varghese_Milestone_2/) — Controlled experiments, unseen test condition and initial analysis.
- [Final Project](Network_Diagnostics_Final/) — Refined diagnostic agent, custom performance analyzer, automated verification and final technical report.

## Limitations

All experiments were conducted in an authorized local lab environment. Successful HTTP health checks do not establish actual order acceptance, production availability or WAN performance.
