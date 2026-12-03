"""Read-only evidence report; never stages, publishes or approves."""
import hashlib
from pathlib import Path
from .manual_review import review
from .publication import git
from . import __version__


def license_kind(path):
    if path.resolve()!=path or not path.is_file(): return 'MISSING_OR_LINK'
    data=path.read_text(encoding='utf-8-sig',errors='replace')
    if 'Apache License' in data and 'Version 2.0' in data: return 'APACHE-2.0_TEXT_DETECTED'
    if 'MIT License' in data and 'Permission is hereby granted' in data: return 'MIT_TEXT_DETECTED'
    return 'UNKNOWN_REVIEW_REQUIRED'


def final_review(root):
    root=Path(root).resolve()
    result=review(root)
    result['version']=__version__
    result['scan_status']=result['status']
    result['status']='MANUAL_APPROVAL_PENDING' if result['status']=='READY_FOR_MANUAL_REVIEW' else 'BLOCKED'
    result['licenses']={'root':license_kind(root/'LICENSE'),'application':license_kind(root/'backuppilot-app'/'LICENSE')}
    result['candidate_sha256']={}
    try:
        for name in result.get('candidate_files',[]):
            path=root/name
            if path.resolve()!=path or not path.is_file(): raise ValueError('Unsafe candidate')
            result['candidate_sha256'][name]=hashlib.sha256(path.read_bytes()).hexdigest()
        email=git(root,'config','--get','user.email').decode().strip()
        result['future_commit_email_noreply']=email.lower().endswith('@users.noreply.github.com')
    except (OSError,ValueError,UnicodeError,__import__('subprocess').SubprocessError):
        result['status']='BLOCKED'
    result['pending']=['Review exact candidate contents and all historical metadata','Confirm license ownership and branding rights','Legal review','Verify remote visibility and security settings','Review CI and explicitly approve publication']
    result['published']=False
    return result
