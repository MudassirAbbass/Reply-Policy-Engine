import argparse
import hashlib
import json
import re
import sqlite3
import unicodedata
from pathlib import Path
from report import save


def precheck(request, policy):
    issues = []
    for field, allowed in [('language','languages'),('tone','tones')]:
        if request.get(field) not in policy[allowed]:
            issues.append('unsupported ' + field)
    if not str(request.get('topic') or '').strip():
        issues.append('missing topic')
    return issues


def postcheck(body, language, policy):
    clean = ' '.join(unicodedata.normalize('NFKC', body).casefold().split())
    issues = []
    if not clean or len(clean.split()) > policy['max_words']:
        issues.append('invalid length')
    if any(re.search(r'(?<!\w)' + re.escape(phrase.casefold()) + r'(?!\w)', clean) for phrase in policy['disallowed']):
        issues.append('restricted wording')
    latin = len(re.findall('[a-z]', clean))
    urdu = len(re.findall(r'[\u0621-\u063a\u0641-\u064a\u0671-\u06d3]', clean))
    if language == 'en' and latin <= urdu or language == 'ur' and urdu <= latin:
        issues.append('script mismatch')
    return issues


def connect(path):
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS drafts(
      id INTEGER PRIMARY KEY, policy_hash TEXT, request TEXT, body TEXT, status TEXT, issues TEXT,
      created TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS decisions(
      draft INTEGER UNIQUE, reviewer TEXT, decision TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    return db


def process(db, policy, request, generate):
    issues = precheck(request, policy)
    body = ''
    if not issues:
        body = generate(request)
        issues = postcheck(body, request['language'], policy)
    approval = policy['approval_all'] or str(request.get('topic') or '').strip().casefold() in {
        t.casefold() for t in policy['approval_topics']}
    status = 'blocked' if issues else ('pending' if approval else 'ready')
    key = hashlib.sha256(json.dumps(policy, sort_keys=True).encode()).hexdigest()
    with db:
        cursor = db.execute('INSERT INTO drafts(policy_hash,request,body,status,issues) VALUES(?,?,?,?,?)',
                            (key, json.dumps({k:v for k,v in request.items() if k!='draft'}), body, status, json.dumps(issues)))
    return dict(id=cursor.lastrowid, status=status, issues=issues, body=body if status == 'ready' else None)


def decide(db, draft, decision, reviewer):
    if not reviewer.strip() or decision not in ('approved','rejected'):
        raise ValueError('Reviewer and valid decision required')
    with db:
        if db.execute("UPDATE drafts SET status=? WHERE id=? AND status='pending'", (decision,draft)).rowcount != 1:
            raise ValueError('Draft is missing or no longer pending')
        db.execute('INSERT INTO decisions(draft,reviewer,decision) VALUES(?,?,?)', (draft, reviewer, decision))
    return dict(id=draft, status=decision, reviewer=reviewer)


def draft(request):
    if request.get('draft','').strip():
        return request['draft']
    language=request['language']
    friendly=request['tone']=='friendly'
    templates={
        'en':('Thanks for getting in touch.' if friendly else 'Thank you for your message.')+' We have received your request about '+request['topic']+'.',
        'ur':('آپ کا شکریہ۔ ' if friendly else 'آپ کے پیغام کا شکریہ۔ ')+'آپ کی درخواست موصول ہو گئی ہے۔'
    }
    return templates[language]


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--policy', type=Path, default=Path('policy.json'))
    p.add_argument('--input', type=Path, default=Path('messages.json'))
    p.add_argument('--out', type=Path, default=Path('outputs'))
    p.add_argument('--decide', type=int)
    p.add_argument('--decision', choices=['approved','rejected'])
    p.add_argument('--reviewer', default='')
    p.add_argument('--pending', action='store_true')
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    db = connect(a.out/'audit.sqlite')
    if a.decide is not None:
        result = decide(db, a.decide, a.decision, a.reviewer)
    elif a.pending:
        result = [dict(id=i, request=json.loads(r), body=b) for i,r,b in db.execute(
            "SELECT id,request,body FROM drafts WHERE status='pending'")]
    else:
        policy = json.loads(a.policy.read_text(encoding='utf8'))
        result = [process(db, policy, r, draft) for r in json.loads(a.input.read_text(encoding='utf8'))]
    receipts=[dict(id=i,draft=b,status=s,policy_sha256=h,reviewer=r,time=t)
              for i,b,s,h,r,t in db.execute('SELECT drafts.id,body,status,policy_hash,reviewer,decisions.created FROM drafts LEFT JOIN decisions ON drafts.id=decisions.draft ORDER BY drafts.id')]
    (a.out/'receipt.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2),encoding='utf8')
    db.close()
    save(a.out, result)
