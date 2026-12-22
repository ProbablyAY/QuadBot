"""Integration barrier regressions, including a real Git pre-commit hook in scratch repos."""
import contextlib
import io
import json
from argparse import Namespace
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import integration as i

w = i.w


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.original = (w.ROOT, w.TASKS)
        base = w.ROOT / 'tmp'
        base.mkdir(exist_ok=True)
        w.ROOT = Path(tempfile.mkdtemp(prefix='integration-', dir=base)).resolve()
        w.TASKS = w.ROOT / 'coordination/tasks'
        self.git('init', '-q')
        self.git('config', '--local', 'user.name', 'QuadBot fixture')
        self.git('config', '--local', 'user.email', 'fixture@example.invalid')
        (w.ROOT / 'docs').mkdir()
        (w.ROOT / 'tools').mkdir()
        for name in ['workspace.py', 'integration.py']:
            shutil.copyfile(self.original[0] / 'tools' / name, w.ROOT / 'tools' / name)
        self.write('.gitignore', '.coordination/\n__pycache__/\n')
        self.write('.gitattributes', '* text=auto eol=lf\n')
        for path in ['AGENTS.md', 'CLAUDE.md', 'PROJECT_MEMORY.md', 'coordination/TASKS.md',
                     'coordination/HANDOFF_TEMPLATE.md', 'docs/COLLABORATION.md',
                     'docs/GIT_AND_RECOVERY.md', 'docs/AGENT_SELECTION.md', 'docs/DECISIONS.md']:
            self.write(path, 'Fixture shared checkpoint\n')
        self.write('source.pdf', 'original reference')
        self.write('docs/SOURCE_MANIFEST.json', json.dumps({'sources': [{
            'path': 'source.pdf', 'bytes': 18,
            'sha256': w.hashlib.sha256(b'original reference').hexdigest()}]}))
        self.git('add', '--', '.gitignore', '.gitattributes', 'source.pdf', 'docs', 'tools',
                 'AGENTS.md', 'CLAUDE.md', 'PROJECT_MEMORY.md', 'coordination')
        self.git('commit', '-qm', 'Fixture baseline before installing hook')
        (w.ROOT / '.githooks').mkdir()
        shutil.copyfile(self.original[0] / '.githooks/pre-commit', w.ROOT / '.githooks/pre-commit')
        self.git('config', '--local', 'core.hooksPath', '.githooks')
        self.claim('TEST-001', 'coordinator', 'docs/a.md')
        self.write('docs/a.md', 'implementation\n')

    def tearDown(self):
        w.ROOT, w.TASKS = self.original
        # Retain ignored scratch repositories for inspection, matching existing tests.

    def git(self, *args, check=True):
        return subprocess.run(['git', '-C', str(w.ROOT), *args], check=check,
                              capture_output=True, text=True)

    def write(self, path, data):
        target = w.ROOT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('w', encoding='utf-8', newline='\n') as f:
            f.write(data)

    def claim(self, task_id, owner, path):
        self.quiet(w.claim, Namespace(id=task_id, owner=owner, scope=[path], objective='test'))
        path = w.task_path(task_id)
        task = json.loads(path.read_text())
        task.update(acceptance=['verified change'], validation=['fixture result'],
                    handoff='coordination/tasks/' + task_id + '-handoff.md')
        self.write(task['handoff'], 'Changed paths, validation, risks and next action recorded.\n')
        w.save(path, task)

    def quiet(self, fn, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return fn(*args)

    def freeze(self, readers=None):
        self.quiet(i.freeze, Namespace(id='INT-001', coordinator='coordinator', reader=readers or []))

    def ack(self, owner='coordinator'):
        self.quiet(i.ack, Namespace(owner=owner, summary='Read shared records; stopped writes'))

    def seal(self):
        self.git('add', '--', 'docs/a.md', 'coordination/tasks', '.githooks/pre-commit')
        self.quiet(i.seal, Namespace(coordinator='coordinator', roster_confirmed=True))
        self.git('add', '--', 'coordination/integrations/INT-001.json')

    def test_real_hook_rejects_missing_freeze_then_accepts_sealed_commit(self):
        self.git('add', '--', 'docs/a.md')
        rejected = self.git('commit', '-qm', 'TEST-001: missing readiness', check=False)
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn('No integration freeze', rejected.stderr + rejected.stdout)
        self.freeze()
        self.ack()
        self.seal()
        self.quiet(i.verify)
        self.git('commit', '-qm', 'TEST-001: acknowledged integration')
        with self.assertRaisesRegex(ValueError, 'HEAD changed'):
            i.verify()
        self.quiet(i.thaw, Namespace(coordinator='coordinator', reason='committed'))
        self.assertFalse(i.local_path().exists())

    def test_all_owners_and_readers_must_acknowledge(self):
        self.claim('TEST-002', 'claude-session', 'docs/b.md')
        self.freeze(['reviewer-session'])
        self.ack()
        with self.assertRaisesRegex(ValueError, 'claude-session'):
            i.validate_acks(i.load())
        self.ack('claude-session')
        with self.assertRaisesRegex(ValueError, 'reviewer-session'):
            i.validate_acks(i.load())
        self.ack('reviewer-session')
        i.validate_acks(i.load())

    def test_blocked_owner_remains_required(self):
        self.claim('TEST-002', 'blocked-session', 'docs/b.md')
        self.quiet(w.finish, Namespace(id='TEST-002', owner='blocked-session', state='blocked', summary='waiting'))
        self.freeze()
        self.ack()
        with self.assertRaisesRegex(ValueError, 'blocked-session'):
            i.validate_acks(i.load())

    def test_workspace_edit_invalidates_every_ack(self):
        self.freeze()
        self.ack()
        self.write('docs/a.md', 'changed after acknowledgement\n')
        with self.assertRaisesRegex(ValueError, 'stale acknowledgement'):
            i.validate_acks(i.load())
        self.ack()
        i.validate_acks(i.load())

    def test_index_changes_after_seal_are_rejected(self):
        self.freeze()
        self.ack()
        self.seal()
        self.git('update-index', '--force-remove', 'docs/a.md')
        with self.assertRaisesRegex(ValueError, 'Staged content changed'):
            i.verify()

    def test_acknowledged_handoff_cannot_be_left_unstaged(self):
        self.git('add', '--', 'coordination/tasks')
        self.write('coordination/tasks/TEST-001-handoff.md', 'New checkpoint for next agent\n')
        self.freeze()
        self.ack()
        self.git('add', '--', 'docs/a.md')
        with self.assertRaisesRegex(ValueError, 'Shared record/handoff must be current'):
            i.seal(Namespace(coordinator='coordinator', roster_confirmed=True))

    def test_missing_handoff_and_foreign_owner_rejected(self):
        task = json.loads(w.task_path('TEST-001').read_text())
        task['handoff'] = ''
        w.save(w.task_path('TEST-001'), task)
        self.freeze()
        with self.assertRaisesRegex(ValueError, 'handoff required'):
            self.ack()
        with self.assertRaisesRegex(ValueError, 'not on roster'):
            self.ack('invented-session')
        with self.assertRaisesRegex(ValueError, 'recorded coordinator'):
            i.thaw(Namespace(coordinator='other', reason='no'))

    def test_claim_and_finish_refuse_during_freeze(self):
        self.freeze()
        with self.assertRaisesRegex(ValueError, 'Integration frozen'):
            self.claim('TEST-002', 'other', 'docs/b.md')
        with self.assertRaisesRegex(ValueError, 'Integration frozen'):
            w.finish(Namespace(id='TEST-001', owner='coordinator', state='done', summary='no'))

    def test_abandon_thaw_preserves_files_and_claims(self):
        self.freeze()
        self.ack()
        self.seal()
        receipt = w.ROOT / 'coordination/integrations/INT-001.json'
        self.quiet(i.thaw, Namespace(coordinator='coordinator', reason='abandon attempt'))
        self.assertTrue(receipt.exists())
        self.assertEqual(w.records()[0]['state'], 'active')
        with self.assertRaisesRegex(ValueError, 'already used'):
            self.freeze()


if __name__ == '__main__':
    unittest.main()
