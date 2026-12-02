"""Reproduce live measurements and save unedited command output in a new directory."""
import argparse
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable
@contextmanager
def service(log, *args):
    with log.open('x') as f:
        p = subprocess.Popen([PYTHON, 'lab/fixture.py', *args], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            line = p.stdout.readline()
            f.write(line)
            if not line.startswith('READY '):
                raise RuntimeError(line + p.stdout.read())
            yield
        finally:
            if p.poll() is None:
                p.terminate()
            tail, _ = p.communicate(timeout=5)
            f.write(tail)

def run(log, cmd, expected=0):
    result = subprocess.run(cmd, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    with log.open('a') as f:
        f.write('$ ' + ' '.join(cmd) + '\n' + result.stdout + f'\nexit_status={result.returncode}\n\n')
    if result.returncode != expected:
        raise RuntimeError(f'{cmd}: {result.returncode} != {expected}')
    return result.stdout

def checks(log, health):
    dns = run(log, ['node','lab/query-dns.cjs'])
    assert 'IN A 127.0.0.1' in dns
    output = run(log, ['curl','--noproxy','*','--connect-timeout','2','--max-time','5','--silent','--show-error','--include','--resolve','orders.test:8765:127.0.0.1','--write-out','\nhttp_code=%{http_code}\n','http://orders.test:8765/health'], 7 if health is None else 0)
    sockets = run(log, ['ss','-4ltn','sport = :8765'])
    if health is None:
        assert 'http_code=000' in output and '127.0.0.1:8765' not in sockets
    else:
        assert 'http_code=200' in output and f'"status":"{health}"' in output and '127.0.0.1:8765' in sockets

def main():
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    out = parser.parse_args().output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    log = out/'commands.txt'
    baseline = out/'healthy.json'
    def measure(name, flags, baseline_path=None):
        dest = out/f'{name}.json'
        cmd = [PYTHON,'tools/latency_probe.py','--samples','10','--output',str(dest)]
        if baseline_path:
            cmd += ['--baseline',str(baseline_path)]
        run(log, cmd)
        data = json.loads(dest.read_text())
        if baseline_path:
            assert set(data['comparison']['flags']) == set(flags), data['comparison']
        else:
            assert data['summary']['healthy'] == 10
        print(name, data['summary'], data['comparison'])
    with service(out/'dns.log','dns'):
        with service(out/'healthy.log','http'):
            checks(log,'ok')
            measure('healthy',[])
            measure('healthy_repeat',[],baseline)
        checks(log,None)
        measure('stopped',['request_errors'],baseline)
        with service(out/'degraded.log','http','--health','degraded'):
            checks(log,'degraded')
            measure('degraded',['nonhealthy_http_or_body'],baseline)
        with service(out/'slow.log','http','--delay-ms','200'):
            checks(log,'ok')
            measure('slow',['elevated_response_latency'],baseline)
        with service(out/'recovery.log','http'):
            checks(log,'ok')
            measure('recovery',[],baseline)
    print('All live lab assertions passed.')

if __name__ == '__main__':
    main()
