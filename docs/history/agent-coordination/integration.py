#!/usr/bin/env python3
"""Cooperative freeze, acknowledgements and a staged commit receipt. Stdlib only."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import workspace as w


def local_path():
    return w.ROOT / '.coordination/integration.json'


def head():
    return w.git('rev-parse', 'HEAD').decode().strip()


def receipt_path(integration_id):
    w.task_path(integration_id)  # Same conservative identifier grammar.
    return 'coordination/integrations/' + integration_id + '.json'


def load():
    if not local_path().exists():
        raise ValueError('No integration freeze; run tools/integration.py freeze first')
    return json.loads(local_path().read_text(encoding='utf-8'))


def assert_not_frozen(root=None):
    if ((root or w.ROOT) / '.coordination/integration.json').exists():
        raise ValueError('Integration frozen: no claim/finish changes until coordinator thaws')


def participants():
    return {t['id']: t['owner'] for t in w.records() if t['state'] not in w.TERMINAL}


def workspace_digest(receipt):
    # Include untracked, nonignored work and HEAD paths, including deletions.
    names = set(w.git('ls-files', '--cached', '--others', '--exclude-standard', '-z').decode().split('\0'))
    names.update(w.git('ls-tree', '-r', '--name-only', '-z', 'HEAD').decode().split('\0'))
    digest = hashlib.sha256()
    for name in sorted(names - {'', receipt}):
        path = w.ROOT / name
        if path.is_symlink():
            data = ('symlink:' + str(path.readlink())).encode()
        else:
            data = path.read_bytes() if path.is_file() else b'<deleted>'
        digest.update(json.dumps([name, hashlib.sha256(data).hexdigest()]).encode())
    return digest.hexdigest()


def index_digest(receipt):
    entries = w.git('ls-files', '--stage', '-z').split(b'\0')
    digest = hashlib.sha256()
    for entry in sorted(e for e in entries if e):
        metadata, name = entry.split(b'\t', 1)
        if name.decode() != receipt:
            digest.update(metadata + b'\t' + name + b'\0')
    return digest.hexdigest()


def validate_freeze(state):
    if head() != state['base_head']:
        raise ValueError('HEAD changed; thaw the completed/abandoned freeze and start a new one')
    if participants() != state['tasks']:
        raise ValueError('Task roster changed during freeze; refresh handoffs and start a new freeze')


def freeze(args):
    with w.gate():
        assert_not_frozen()
        receipt = receipt_path(args.id)
        if (w.ROOT / receipt).exists():
            raise ValueError('Integration ID already used; choose a new ID')
        roster = participants()
        owners = sorted(set(roster.values()) | set(args.reader) | {args.coordinator})
        state = {'id': args.id, 'coordinator': args.coordinator, 'base_head': head(),
                 'tasks': roster, 'participants': owners, 'receipt': receipt,
                 'created': w.stamp(), 'acknowledgements': {}, 'sealed': False}
        w.save(local_path(), state)
    print('Frozen ' + args.id + '; acknowledgements required: ' + ', '.join(owners))


def ack(args):
    with w.gate():
        state = load()
        validate_freeze(state)
        if state['sealed']:
            raise ValueError('Already sealed; thaw before changing acknowledgements')
        if args.owner not in state['participants']:
            raise ValueError('Session not on roster; thaw and include it with --reader')
        for task in w.records():
            if task['id'] in state['tasks'] and task['owner'] == args.owner:
                handoff = task.get('handoff', '')
                if (not handoff or not task.get('acceptance') or not task.get('validation') or
                        not (w.ROOT / w.scope(handoff)).is_file()):
                    raise ValueError('Current acceptance, validation and handoff required: ' + task['id'])
        state['acknowledgements'][args.owner] = {
            'base_head': head(), 'workspace_digest': workspace_digest(state['receipt']),
            'summary': args.summary, 'at': w.stamp()}
        w.save(local_path(), state)
    print(args.owner + ': acknowledged current shared records and stopped edits')


def validate_acks(state):
    validate_freeze(state)
    digest = workspace_digest(state['receipt'])
    for owner in state['participants']:
        ack_record = state['acknowledgements'].get(owner, {})
        if ack_record.get('base_head') != head() or ack_record.get('workspace_digest') != digest:
            raise ValueError('Missing or stale acknowledgement: ' + owner)


def validate_records_in_index(state):
    required = {'AGENTS.md', 'CLAUDE.md', 'PROJECT_MEMORY.md', 'coordination/TASKS.md',
                'coordination/HANDOFF_TEMPLATE.md', 'docs/COLLABORATION.md',
                'docs/GIT_AND_RECOVERY.md', 'docs/AGENT_SELECTION.md', 'docs/DECISIONS.md'}
    for task in w.records():
        if task['id'] in state['tasks']:
            required.add('coordination/tasks/' + task['id'] + '.json')
            required.add(w.scope(task['handoff']))
    indexed = set(w.git('ls-files', '-z').decode().split('\0'))
    unstaged = set(w.git('diff', '--name-only', '-z').decode().split('\0'))
    for name in sorted(required):
        if name not in indexed or name in unstaged or not (w.ROOT / name).is_file():
            raise ValueError('Shared record/handoff must be current in the index: ' + name)


def seal(args):
    with w.gate():
        state = load()
        if args.coordinator != state['coordinator'] or not args.roster_confirmed:
            raise ValueError('Recorded coordinator must confirm all known sessions are on roster')
        validate_acks(state)
        validate_records_in_index(state)
        staged = set(w.git('diff', '--cached', '--name-only', '-z').decode().split('\0')) - {''}
        unstaged = set(w.git('diff', '--name-only', '-z').decode().split('\0')) - {''}
        if not staged or (staged & unstaged):
            raise ValueError('Stage intended changes first; staged paths must have no unstaged edits')
        state.update(sealed=True, sealed_at=w.stamp(), staged_digest=index_digest(state['receipt']),
                     workspace_digest=workspace_digest(state['receipt']), roster_confirmed=True)
        path = w.ROOT / state['receipt']
        path.parent.mkdir(parents=True, exist_ok=True)
        w.save(path, state)
        w.save(local_path(), state)
    print('Sealed. Stage ONLY the receipt next: ' + state['receipt'])


def verify():
    state = load()
    if not state.get('sealed') or not state.get('roster_confirmed'):
        raise ValueError('Integration is not sealed')
    validate_acks(state)
    validate_records_in_index(state)
    if index_digest(state['receipt']) != state['staged_digest']:
        raise ValueError('Staged content changed after seal; thaw and repeat freeze')
    if json.loads(w.snapshot(state['receipt'], True)) != state:
        raise ValueError('Stage the exact sealed integration receipt')
    if (w.ROOT / state['receipt']).read_bytes() != w.snapshot(state['receipt'], True):
        raise ValueError('Receipt has unstaged edits')
    print('Integration receipt: roster, current handoffs, acknowledgements and staged content OK')


def thaw(args):
    with w.gate():
        state = load()
        if args.coordinator != state['coordinator']:
            raise ValueError('Only the recorded coordinator may thaw')
        current = head()
        if current != state['base_head']:
            # Recognize only the commit that actually contains this receipt.
            committed = json.loads(w.git('show', 'HEAD:' + state['receipt']))
            if committed != state or w.git('rev-parse', 'HEAD^').decode().strip() != state['base_head']:
                raise ValueError('Unexpected HEAD/receipt; inspect manually before recovery')
        local_path().unlink()
    print('Thawed: ' + args.reason + '. Every session must reread shared records at HEAD ' + current)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    f = sub.add_parser('freeze')
    f.add_argument('id')
    f.add_argument('--coordinator', required=True)
    f.add_argument('--reader', action='append', default=[])
    a = sub.add_parser('ack')
    a.add_argument('--owner', required=True)
    a.add_argument('--summary', required=True)
    s = sub.add_parser('seal')
    s.add_argument('--coordinator', required=True)
    s.add_argument('--roster-confirmed', action='store_true', required=True)
    sub.add_parser('verify')
    t = sub.add_parser('thaw')
    t.add_argument('--coordinator', required=True)
    t.add_argument('--reason', required=True)
    args = parser.parse_args()
    try:
        if args.command == 'verify':
            verify()
        else:
            globals()[args.command](args)
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        print('ERROR: ' + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
