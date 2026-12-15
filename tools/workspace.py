#!/usr/bin/env python3
"""QuadBot cooperative task reservations and staged-snapshot checks. Stdlib only."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / 'coordination/tasks'
TERMINAL = {'done', 'cancelled'}


def git(*args):
    return subprocess.run(['git', '-c', 'safe.directory=' + str(ROOT), '-C', str(ROOT), *args], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def task_path(task_id):
    if not re.fullmatch(r'[A-Z][A-Z0-9]*-[0-9]{3,}', task_id):
        raise ValueError('Task ID must look like HW-001')
    return TASKS / (task_id + '.json')


def scope(value):
    value = value.replace('\\', '/')
    if value.startswith('/'):
        raise ValueError('Scope must be repository-relative')
    value = value.rstrip('/') or '.'
    p = PurePosixPath(value)
    if p.is_absolute() or '..' in p.parts or ':' in value or any(c in value for c in '*?[]'):
        raise ValueError('Scope must be a literal repository-relative file/directory')
    if p.parts and p.parts[0].lower() in {'.git', '.coordination', '.tools', '.worktrees', 'tmp'}:
        raise ValueError('Internal/private paths cannot be claimed')
    resolved = (ROOT / value).resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError('Scope escapes QuadBot (possibly through a symlink)')
    return p.as_posix()


def overlaps(a, b):
    a, b = a.casefold(), b.casefold()
    return a == '.' or b == '.' or a == b or a.startswith(b + '/') or b.startswith(a + '/')


def records():
    result = []
    for p in sorted(TASKS.glob('*.json')):
        data = json.loads(p.read_text(encoding='utf-8'))
        if task_path(data['id']) != p or not data.get('owner'):
            raise ValueError('Invalid task identity: ' + str(p))
        if data.get('state') not in {'active', 'blocked', 'done', 'cancelled'}:
            raise ValueError('Invalid task state: ' + str(p))
        if not data.get('scopes'):
            raise ValueError('Missing scopes: ' + str(p))
        for item in data['scopes']:
            scope(item)
        result.append(data)
    return result


@contextlib.contextmanager
def gate():
    # Fail closed: never expire or steal a claim gate automatically.
    if not (ROOT / '.git').is_dir():
        raise ValueError('Use the primary checkout, not a linked worktree')
    local = ROOT / '.coordination'
    local.mkdir(exist_ok=True)
    lock = local / 'gate.lock'
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise ValueError('Claim gate busy/stale; coordinator must inspect .coordination/gate.lock')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump({'pid': os.getpid(), 'created': stamp()}, f)
        yield
    finally:
        lock.unlink()


def save(path, data):
    temporary = path.with_suffix('.json.tmp')
    with temporary.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=2)
        f.write('\n')
    temporary.replace(path)


def claim(args):
    path = task_path(args.id)
    requested = sorted(set([scope(x) for x in args.scope] +
                           ['coordination/tasks/' + path.name]))
    with gate():
        from integration import assert_not_frozen
        assert_not_frozen(ROOT)
        TASKS.mkdir(parents=True, exist_ok=True)
        existing = records()
        if path.exists():
            raise ValueError('Task ID already exists; use a new ID or coordinate handoff')
        for task in existing:
            if task['state'] not in TERMINAL:
                for old in task['scopes']:
                    for new in requested:
                        if overlaps(old, new):
                            raise ValueError(f"Scope {new} overlaps {task['id']} ({task['owner']}): {old}")
        save(path, {'id': args.id, 'owner': args.owner, 'state': 'active',
                    'objective': args.objective, 'scopes': requested,
                    'acceptance': [], 'dependencies': [], 'created': stamp(),
                    'updated': stamp(), 'summary': '', 'validation': [], 'handoff': ''})
    print('Claimed ' + args.id + ' for ' + args.owner)


def finish(args):
    with gate():
        from integration import assert_not_frozen
        assert_not_frozen(ROOT)
        path = task_path(args.id)
        task = json.loads(path.read_text(encoding='utf-8'))
        if task['owner'] != args.owner:
            raise ValueError('Only the recorded owner can finish this task')
        if task['state'] in TERMINAL:
            raise ValueError('Task already released; create a new task instead')
        if args.state == 'done':
            handoff = task.get('handoff', '')
            if (not handoff or not task.get('acceptance') or not task.get('validation') or
                    not task.get('integration') or not (ROOT / scope(handoff)).is_file()):
                raise ValueError('Done requires acceptance, validation, handoff and coordinator integration record')
        task.update(state=args.state, summary=args.summary, updated=stamp())
        save(path, task)
    print(args.id + ': ' + args.state)


def snapshot(path, staged):
    return git('show', ':' + path) if staged else (ROOT / path).read_bytes()


def check(staged=False):
    errors = []
    manifest = json.loads(snapshot('docs/SOURCE_MANIFEST.json', staged))
    for item in manifest['sources']:
        data = snapshot(item['path'], staged)
        if hashlib.sha256(data).hexdigest() != item['sha256'] or len(data) != item['bytes']:
            errors.append('Original source changed: ' + item['path'])
    entries = git('ls-files', '-z').decode('utf-8').split('\0')
    if not staged:
        # Include new project files but honor ignored private/generated paths.
        entries += git('ls-files', '--others', '--exclude-standard', '-z').decode('utf-8').split('\0')
    forbidden = {'.tools', '.coordination', '.worktrees', 'tmp', '.venv', '.aws', '.ssh'}
    secret_names = {'credentials.json', 'secrets.json', '.mcp.json'}
    secret_re = re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bAKIA[A-Z0-9]{16}\b|\bghp_[A-Za-z0-9]{30,}|\bgithub_pat_[A-Za-z0-9_]{30,}|\bsk-proj-[A-Za-z0-9_-]{30,}')
    for name in sorted(set(entries) - {''}):
        p = PurePosixPath(name)
        if (forbidden.intersection(part.casefold() for part in p.parts) or p.name.casefold() in secret_names or
            (p.name.startswith('.env') and p.name != '.env.example') or
            name in {'.claude/settings.local.json', '.codex/config.toml'} or
            p.suffix.lower() in {'.pem', '.key'}):
            errors.append('Private/generated path included: ' + name)
            continue
        data = snapshot(name, staged)
        if len(data) > 50 * 1024 * 1024:
            errors.append('File exceeds 50 MiB; agree a storage plan: ' + name)
        if b'\0' not in data and len(data) < 2 * 1024 * 1024:
            if secret_re.search(data):
                errors.append('Possible credential in ' + name)
            if re.search(rb'(?m)^(?:<<<<<<< |>>>>>>> |=======$)', data):
                errors.append('Possible merge conflict in ' + name)
        if name.startswith('coordination/tasks/') and name.endswith('.json'):
            task = json.loads(data)
            if task.get('state') not in {'active', 'blocked', 'done', 'cancelled'}:
                errors.append('Invalid task state: ' + name)
    # Validate ownership against the same snapshot that will be committed.
    task_records = [json.loads(snapshot(n, staged)) for n in sorted(set(entries) - {''})
                    if n.startswith('coordination/tasks/') and n.endswith('.json')]
    active = [t for t in task_records if t['state'] not in TERMINAL]
    for task in task_records:
        if task['state'] == 'done':
            handoff = task.get('handoff', '')
            if not handoff or not task.get('acceptance') or not task.get('validation') or not task.get('integration'):
                errors.append('Done task lacks acceptance/validation/handoff/integration: ' + task['id'])
            elif scope(handoff) not in entries:
                errors.append('Done task handoff missing from snapshot: ' + task['id'])
    for i, first in enumerate(active):
        for second in active[i + 1:]:
            if any(overlaps(scope(a), scope(b)) for a in first['scopes'] for b in second['scopes']):
                errors.append('Overlapping active tasks: ' + first['id'] + ' / ' + second['id'])
    diff_args = ['diff'] + (['--cached'] if staged else []) + ['--check']
    diff = subprocess.run(['git', '-c', 'safe.directory=' + str(ROOT), '-C', str(ROOT), *diff_args], capture_output=True, text=True)
    if diff.returncode:
        errors.append('Whitespace/conflict check: ' + diff.stdout.strip() + diff.stderr.strip())
    if errors:
        raise ValueError('\n'.join(errors))
    print(('Staged snapshot' if staged else 'Workspace') + ': source hashes, task claims, private paths, credential patterns, conflicts, file sizes and whitespace OK')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('status')
    c = sub.add_parser('claim')
    c.add_argument('id')
    c.add_argument('--owner', required=True)
    c.add_argument('--scope', action='append', required=True)
    c.add_argument('--objective', required=True)
    f = sub.add_parser('finish')
    f.add_argument('id')
    f.add_argument('--owner', required=True)
    f.add_argument('--state', choices=['done', 'blocked', 'cancelled'], required=True)
    f.add_argument('--summary', required=True)
    v = sub.add_parser('check')
    v.add_argument('--staged', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'claim':
            claim(args)
        elif args.command == 'finish':
            finish(args)
        elif args.command == 'check':
            check(args.staged)
        else:
            for task in records():
                print(f"{task['id']} | {task['state']} | {task['owner']} | {', '.join(task['scopes'])}")
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        print('ERROR: ' + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
