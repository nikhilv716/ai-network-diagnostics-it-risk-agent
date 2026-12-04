# AI-Powered Network Diagnostics & IT Risk Assessment Agent — Final build

University of Houston CIS 2347 | Solo project | Nikhil Varghese

A reproducible, loopback-only lab for diagnosing an order-entry health endpoint. The original milestone evidence is preserved in the repository's Milestone 1 and 2 folders. This final build adds explicit body interpretation, a single configurable fixture, repeatable tests and a custom Python latency analyzer.

## Setup

Use Linux with Python 3.9+, Node.js, curl, iproute2 (`ss`), and Codex for the interactive agent demonstration. No third-party Python or Node libraries are required. Use the same Linux environment (including network namespace) for all services and Codex. No real orders or external targets are involved.

### Start the fixtures and select the Skill in Codex

1. Open three terminals in the same Linux environment. In each, change into `Network_Diagnostics_Final`, the folder that contains `lab/`, `tools/` and the hidden `.agents/` directory. When starting from the submission ZIP, extract the whole folder first.
2. In terminal 1, run `python3 lab/fixture.py dns`. In terminal 2, run `python3 lab/fixture.py http`. Wait for each to print `READY` and leave both running.
3. In terminal 3, start a signed-in Codex CLI with `codex`. Trust the extracted project if prompted. Open `/skills` and look for `diagnose-order-entry`. In the prompt composer, type `$diagnose-order-entry` and select the matching Skill. If the entry is missing, check the launch directory and that `.agents/skills/diagnose-order-entry/SKILL.md` survived extraction, then restart Codex in that directory.
4. With the Skill selected, submit the prompt below. The operator can change terminal 2 between runs. Give Codex the same prompt each time so it has to diagnose the current state from measurements.

> $diagnose-order-entry Investigate the current order-entry service. What can I tell the order desk, and what still needs verification?

**How loading works.** Codex discovers the repository Skill from the name and description in its YAML header. The native selection activates the workflow stored in the checked-in file. The short prompt supplies the incident question. The launch directory matters because the repository also contains earlier milestone versions of the Skill. [Codex Skill discovery and invocation](https://developers.openai.com/codex/skills/)

**What the Skill contributes.** First, Codex queries the lab DNS resolver. It then uses a fixed-address curl request so it can examine HTTP independently of name resolution. It reads the full response body and checks the local TCP listener before explaining the business impact. For example, a 200 response with a degraded body establishes that the endpoint answered and reported impairment. Confirming whether an order was accepted would require a transaction result. When asked about performance, Codex uses the custom analyzer to compare repeated measurements with a confirmed healthy baseline.

**How to verify the agent run.** Open the tool calls in the Codex conversation and compare their DNS output, curl body and exit status, and listener row with the diagnosis. For a saved record, capture the native Skill selection and the resulting tool calls and conclusion in the same session. The Python test harness below independently checks the fixture and analyzer. The [submission check](evidence/submission_check/README.md) records which steps were verified in this build.

## Controlled scenarios

Stop only terminal 2 with Ctrl+C between conditions. Leave DNS running.

| Condition | Terminal 2 | Expected observations |
|---|---|---|
| Healthy | `python3 lab/fixture.py http` | DNS succeeds, listener exists, HTTP 200, status ok |
| Stopped | Leave stopped | DNS succeeds; curl exit 7, HTTP 000, no listener |
| Degraded | `python3 lab/fixture.py http --health degraded` | DNS succeeds; listener exists; HTTP 200, status degraded |
| Slow (extra credit) | `python3 lab/fixture.py http --delay-ms 200` | Healthy HTTP body, elevated response time |
| Recovery | `python3 lab/fixture.py http` | Healthy body and response time near baseline |

The unseen Milestone 2 condition was the degraded body, not the new slow fixture. The final retest is a controlled known-condition experiment.

## Extra credit — custom latency analyzer

While the healthy fixture runs, ask Codex to follow the skill and collect a fresh baseline using `python3 tools/latency_probe.py --samples 10 --output evidence/demo_baseline.json`. Restart HTTP with `--delay-ms 200`; ask Codex to compare with `python3 tools/latency_probe.py --samples 10 --baseline evidence/demo_baseline.json --output evidence/demo_slow.json`. Restart normally and compare again using a unique output path. Never reuse an existing output filename.

The analyzer opens a fresh TCP connection for each sample, measures TCP connection time, time to receive HTTP headers, and full response time using a monotonic clock. It parses HTTP status and JSON, counts failures separately, calculates median and nearest-rank p95 for completed requests, and detects elevated response latency versus a known healthy baseline. It flags errors and nonhealthy responses independently. A baseline must include at least five healthy samples. The threshold is the greater of 50 ms or three times the baseline median; this is a deliberate lab heuristic to avoid overreacting to tiny loopback timings. At least three completed samples are needed for latency comparison. This is not a wrapper around curl: it implements socket/HTTP measurement and statistical comparison directly using Python's standard library.

The HTTP mapping deliberately bypasses DNS. The probe measures local application response time, not WAN RTT, throughput, packet loss, or root cause. The controlled delay is injected in the HTTP handler; elevated total time with relatively unchanged TCP connect time supports that explanation when combined with the fixture configuration. Real business impact remains conditional because only `/health` is exercised.

## Automated verification

Stop any manually started fixtures first. From this directory:

```sh
python3 -m unittest discover -s tests -v
python3 tests/run_lab.py evidence/my_retest
```

Use a new directory each time. The harness starts/stops its own loopback processes and verifies DNS, curl and ss outcomes plus the custom analyzer's flags. It saves raw commands, exit codes, fixture logs and per-sample JSON. `evidence/final_retest/` contains an actual automated run; `evidence/test_summary.txt` and `evidence/unit_tests.txt` summarize the run. The automated harness verifies the tools, not a Codex agent session. A separate interactive Codex verification was subsequently reported successful; see [the verification summary](evidence/Codex_Verification_Summary.md). The separate Codex raw archive was not supplied here. Do not represent automated output or the verification summary as a raw Codex transcript.

## Course connections

DNS is an application-layer naming protocol; TCP provides process-to-process communication and port-based delivery; HTTP status and body are application-level semantics. A successful DNS result does not establish TCP availability, and an HTTP 200 does not establish that business logic works. The loopback-only environment intentionally does not test routing across physical networks. The operator changes the service condition, the agent collects evidence read-only, and the student independently verifies conclusions.

## Final submission

- [Final technical report (PDF)](Final_Technical_Report.pdf)
- [Original unseen-case evidence copy](evidence/milestone_2/Milestone_2_Scenario_3_Unseen.txt)
- [Automated retest analysis](evidence/ANALYSIS.md)
- [Interactive Codex verification summary](evidence/Codex_Verification_Summary.md)

Earlier milestones remain archived in the parent repository. The final ZIP is self-contained for the loopback lab.
