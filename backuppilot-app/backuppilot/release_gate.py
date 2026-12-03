"""Read-only release readiness check; never stages, commits or publishes."""
import shutil
import os
import subprocess
import tempfile
from pathlib import Path
from .publication import audit, git


def independent_scan(root, executable):
    flags = ['--redact=100', '--exit-code=42', '--no-banner', '--ignore-gitleaks-allow']
    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp) / 'candidate'
        staging.mkdir()
        paths = git(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard').split(b'\0')
        for raw in set(paths) - {b''}:
            rel = raw.decode('utf-8'); src = root / rel
            if not src.exists(): continue
            if src.resolve() != src or not src.is_file(): raise ValueError('Unsafe candidate')
            dst = staging / rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, dst)
        results = {}
        for mode, args in [('history', ['git', '--log-opts=--all HEAD', str(root)]), ('candidate', ['dir', str(staging)])]:
            r = subprocess.run([executable, *args, *flags], cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300)
            results[mode] = 'PASS' if r.returncode == 0 else 'FINDINGS' if r.returncode == 42 else 'ERROR'
        return results


def find_gitleaks():
    found = shutil.which('gitleaks')
    if found: return found
    if os.name == 'nt':
        base = Path(os.environ.get('LOCALAPPDATA', str(Path.home()/'AppData/Local')))/'Microsoft'/'WinGet'
        link = base/'Links'/'gitleaks.exe'
        if link.is_file(): return str(link)
    return None


def readiness(root):
    root = Path(root).resolve()
    primary = audit(root)
    result = {'status':'BLOCKED', 'primary':primary, 'independent':{}, 'manual_review_required':True, 'published':False}
    if primary['status'] != 'PASS': return result
    executable = find_gitleaks()
    if not executable:
        result['independent'] = {'status':'MISSING'}; return result
    try:
        result['independent'] = independent_scan(root, executable)
        result['candidate_files'] = sorted(set(git(root,'ls-files','-z','--cached','--others','--exclude-standard').decode().split('\0'))-{''})
        if result['independent'] == {'history':'PASS','candidate':'PASS'}: result['status']='READY_FOR_MANUAL_REVIEW'
    except (OSError, ValueError, UnicodeError, subprocess.SubprocessError):
        result['independent']={'status':'ERROR'}
    return result
