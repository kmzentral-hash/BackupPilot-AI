import json
import os
import re
import shutil
import subprocess
from pathlib import Path, PureWindowsPath, PurePosixPath


def disjoint(a, b):
    a, b = Path(a).resolve(), Path(b).resolve()
    if a == b or a in b.parents or b in a.parents:
        raise ValueError('Quell-, Repository- und Restore-Ordner müssen getrennt sein.')


def local_path(value):
    if not value or not Path(value).is_absolute():
        raise ValueError('Bitte einen absoluten lokalen Pfad wählen.')
    if str(value).startswith(('\\\\', '//')):
        raise ValueError('Netzwerkpfade werden nicht unterstützt.')
    p = Path(value).resolve()
    if str(p).startswith(('\\\\', '//')):
        raise ValueError('Netzwerkpfade werden nicht unterstützt.')
    return p


def snapshot_path(source, windows):
    p = PureWindowsPath(source) if windows else PurePosixPath(source)
    if not p.is_absolute():
        raise ValueError('Absoluter Quellpfad erforderlich.')
    if windows:
        if not re.fullmatch(r'[A-Za-z]:', p.drive):
            raise ValueError('Nur lokale Windows-Laufwerke werden unterstützt.')
        return '/' + p.drive[0].upper() + ('/' + '/'.join(p.parts[1:]) if len(p.parts)>1 else '')
    return p.as_posix()


RESTIC_LOCK_EXIT_CODE = 11


class ResticLockError(RuntimeError):
    """Restic could not acquire a repository lock (not proof of a stale lock)."""

    def __init__(self):
        super().__init__(
            'Restic konnte das Repository nicht sperren. Ein anderer Vorgang kann es gerade nutzen. '
            'Warte, bis alle Restic-Vorgänge für dieses Repository beendet sind. '
            'Prüfe nach einem Abbruch zuerst die Integrität. Bleibt die Sperre bestehen, '
            'folge der Restic-Hilfe im README. BackupPilot entfernt keine Sperren.'
        )


class Engine:
    def __init__(self, executable, repo, password):
        self.exe = str(Path(executable).resolve()) if executable else shutil.which('restic')
        if not self.exe or not Path(self.exe).is_file() or Path(self.exe).name.lower() not in ('restic', 'restic.exe'):
            raise ValueError('Restic fehlt. Bitte restic.exe auswählen.')
        self.repo = local_path(repo)
        if not password or '\n' in password or '\r' in password or '\x00' in password:
            raise ValueError('Ein gültiges Repository-Passwort ist erforderlich.')
        self.password = password

    def run(self, *args, redact=True):
        env = {k:v for k,v in os.environ.items() if not k.upper().startswith('RESTIC_')}
        env['RESTIC_PASSWORD'] = self.password
        result = subprocess.run([self.exe, '-r', str(self.repo), *args], env=env,
                                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                encoding='utf-8', errors='replace', shell=False, timeout=86400)
        if result.returncode == RESTIC_LOCK_EXIT_CODE:
            raise ResticLockError()
        output = (result.stdout + '\n' + result.stderr).replace(self.password, '[REDACTED]')
        if result.returncode:
            raise RuntimeError(f'Restic Exit {result.returncode}: {output[-4000:]}')
        return output if redact else result.stdout

    def init(self):
        if self.repo.exists() and (not self.repo.is_dir() or any(self.repo.iterdir())):
            raise ValueError('Nur ein neuer oder leerer Ordner darf initialisiert werden.')
        return self.run('init')

    def backup(self, source):
        source = local_path(source)
        disjoint(source, self.repo)
        if not source.is_dir():
            raise ValueError('Quellordner fehlt.')
        return self.run('backup', '--', str(source))

    def backup_progress(self, source, callback):
        source = local_path(source)
        disjoint(source, self.repo)
        if not source.is_dir(): raise ValueError('Quellordner fehlt.')
        env = {k:v for k,v in os.environ.items() if not k.upper().startswith('RESTIC_')}
        env['RESTIC_PASSWORD'] = self.password
        import threading
        with subprocess.Popen([self.exe, '-r', str(self.repo), 'backup', '--json', '--', str(source)], env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace') as proc:
            timer = threading.Timer(86400, proc.kill); timer.start()
            summary = None
            try:
                for line in proc.stdout:
                    try: record = json.loads(line)
                    except ValueError: continue
                    if record.get('message_type') == 'status':
                        callback({k:record[k] for k in ('percent_done','files_done','total_files','bytes_done','total_bytes') if isinstance(record.get(k),(float,int))})
                    elif record.get('message_type') == 'summary':
                        summary = {k:record[k] for k in ('files_new','files_changed','files_unmodified','total_files_processed','total_bytes_processed','snapshot_id') if k in record}
                code = proc.wait()
                if code == RESTIC_LOCK_EXIT_CODE:
                    raise ResticLockError()
                if code: raise RuntimeError(f'Restic Backup Exit {code}; Diagnose und Repository prüfen.')
                if summary is None: raise RuntimeError('Restic lieferte keine Backup-Zusammenfassung.')
                callback({'percent_done':1.0})
                return summary
            finally:
                timer.cancel()
                if proc.poll() is None: proc.kill(); proc.wait()

    def snapshots(self):
        return self.run('snapshots')

    def check(self):
        return self.run('check', '--read-data')

    def restore(self, snapshot, target, source):
        if not re.fullmatch(r'[0-9a-f]{8,64}', snapshot):
            raise ValueError('Bitte eine konkrete Snapshot-ID eingeben.')
        target = local_path(target)
        disjoint(target, self.repo)
        disjoint(target, local_path(source))
        if target.exists() and (not target.is_dir() or any(target.iterdir())):
            raise ValueError('Restore-Ziel muss neu oder leer sein.')
        # Resolve the selected source against the actual snapshot tree, not the host drive syntax.
        expected = local_path(source)
        wanted = snapshot_path(str(expected), os.name == 'nt')
        listing = self.run('ls', '--json', snapshot, redact=False)
        nodes = [json.loads(line) for line in listing.splitlines() if line.strip()]
        matches = [n['path'] for n in nodes if n.get('type') == 'dir' and isinstance(n.get('path'), str)
                   and (n['path'].replace('\\', '/').casefold() == wanted.casefold() if os.name == 'nt' else n['path'] == wanted)]
        if len(matches) != 1:
            raise ValueError('Quellordner nicht eindeutig im Snapshot gefunden. Originalen Quellpfad auswählen.')
        subtree = matches[0].replace('\\', '/')
        return self.run('restore', snapshot + ':' + subtree, '--target', str(target))
