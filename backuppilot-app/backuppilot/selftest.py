"""Isolated Restic round trip, with separate cleanup diagnostics."""
import hashlib
import json
import secrets
import tempfile
import shutil
from pathlib import Path
from .engine import Engine


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run(exe):
    base = Path(tempfile.mkdtemp(prefix='backuppilot-test-'))
    result = {'status': 'FAIL', 'checks': []}
    try:
        source = base / 'synthetic'; source.mkdir()
        sample = source / 'backuppilot-test.txt'
        sample.write_bytes(b'STUDIO M360 test\n' + secrets.token_bytes(128))
        e = Engine(exe, str(base/'repository'), secrets.token_hex(32))
        for name, operation in [('init', e.init), ('backup', lambda: e.backup(str(source))), ('check', e.check)]:
            print('Selbsttest: '+name,flush=True); operation(); result['checks'].append(name)
        snapshots = json.loads(e.run('snapshots','--json', redact=False))
        if len(snapshots) != 1: raise RuntimeError('Unexpected snapshot count')
        result['checks'].append('snapshot')
        target = base/'restore'
        print('Selbsttest: restore',flush=True)
        e.restore(snapshots[0]['id'], str(target), str(source))
        result['checks'].append('restore')
        restored = target / sample.name
        if not restored.is_file() or digest(restored) != digest(sample):
            raise RuntimeError('Restore hash mismatch')
        result['checks'].append('sha256'); result['status'] = 'PASS'
    except Exception as exc:
        result['error'] = str(exc)
    finally:
        try:
            shutil.rmtree(base)
            result['cleanup'] = 'PASS'
        except OSError as exc:
            result['cleanup'] = 'FAIL'; result['cleanup_error'] = str(exc)
            result['remaining_test_directory'] = str(base)
            result['status'] = 'FAIL'
    return result
