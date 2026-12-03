"""Read-only local publication inventory; does not approve or publish."""
import hashlib
from pathlib import Path
from .publication import git
from .release_gate import readiness

DOCS = ('README.md','LICENSE','.gitignore','SECURITY.md','DISCLAIMER.md','PRIVACY.md')
def review(root):
    root = Path(root).resolve()
    result = readiness(root)
    docs = {}
    for name in DOCS:
        a, b = root/name, root/'backuppilot-app'/name
        if not a.is_file() or not b.is_file() or a.resolve()!=a or b.resolve()!=b:
            docs[name] = 'MISSING_OR_LINK'
        else:
            docs[name] = 'IDENTICAL' if a.read_bytes()==b.read_bytes() else 'DIFFERENT_REVIEW_REQUIRED'
    result['root_documents'] = docs
    try:
        raw = git(root,'log','--all','--format=%ae%n%ce').decode('utf-8').splitlines()
        emails = set(x.strip() for x in raw if x.strip())
        result['commit_email_review'] = {'distinct_count':len(emails),'non_noreply_count':sum(not x.lower().endswith('@users.noreply.github.com') for x in emails)}
    except (OSError,ValueError,UnicodeError, __import__('subprocess').SubprocessError):
        result['commit_email_review'] = {'status':'ERROR'}
    result['manual_review_required'] = True
    result['published'] = False
    return result
