"""Focused checks for collaboration guardrails; fixtures stay under QuadBot/tmp."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from argparse import Namespace

spec = importlib.util.spec_from_file_location('workspace', Path(__file__).with_name('workspace.py'))
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


class GuardrailTests(unittest.TestCase):
    def setUp(self):
        self.original = (w.ROOT, w.TASKS)
        base = w.ROOT / 'tmp'
        base.mkdir(exist_ok=True)
        self.fixture = tempfile.mkdtemp(prefix='guardrails-', dir=base)
        w.ROOT = Path(self.fixture).resolve()
        w.TASKS = w.ROOT / 'coordination/tasks'
        subprocess.run(['git', 'init', '-q', str(w.ROOT)], check=True)
        (w.ROOT / 'docs').mkdir()
        (w.ROOT / 'source.pdf').write_bytes(b'original reference')
        manifest = {'sources': [{'path': 'source.pdf', 'bytes': 18,
                    'sha256': w.hashlib.sha256(b'original reference').hexdigest()}]}
        (w.ROOT / 'docs/SOURCE_MANIFEST.json').write_text(json.dumps(manifest))
        (w.ROOT / '.gitignore').write_text('.coordination/\n')

    def tearDown(self):
        w.ROOT, w.TASKS = self.original
        # Git fixture files may be read-only on Windows; retain for inspection.

    def claim(self, task, owner, path):
        with contextlib.redirect_stdout(io.StringIO()):
            w.claim(Namespace(id=task, owner=owner, scope=[path], objective='test'))

    def test_case_insensitive_parent_scope_collision(self):
        self.claim('TEST-001', 'a', 'PCB Design/project')
        with self.assertRaisesRegex(ValueError, 'overlaps'):
            self.claim('TEST-002', 'b', 'pcb design/PROJECT/board.kicad_pcb')
        self.claim('TEST-003', 'b', 'docs/independent.md')

    def test_escape_and_globs_rejected(self):
        for path in ['../outside', 'C:/outside', '/outside', 'docs/*', '.git/config']:
            with self.subTest(path=path), self.assertRaises(ValueError):
                w.scope(path)

    def test_owner_and_blocked_claim(self):
        self.claim('TEST-001', 'a', 'docs/design.md')
        with self.assertRaisesRegex(ValueError, 'recorded owner'):
            w.finish(Namespace(id='TEST-001', owner='b', state='done', summary='no'))
        with contextlib.redirect_stdout(io.StringIO()):
            w.finish(Namespace(id='TEST-001', owner='a', state='blocked', summary='waiting'))
        with self.assertRaisesRegex(ValueError, 'overlaps'):
            self.claim('TEST-002', 'b', 'docs/design.md')
        with self.assertRaisesRegex(ValueError, 'Done requires'):
            w.finish(Namespace(id='TEST-001', owner='a', state='done', summary='premature'))
        path = w.task_path('TEST-001')
        task = json.loads(path.read_text())
        handoff = 'coordination/tasks/TEST-001-handoff.md'
        (w.ROOT / handoff).write_text('Reviewed fixture handoff\n')
        task.update(acceptance=['met'], validation=['passed'], handoff=handoff,
                    integration={'reviewed_by': 'fixture-coordinator', 'reference': 'fixture integration'})
        w.save(path, task)
        with contextlib.redirect_stdout(io.StringIO()):
            w.finish(Namespace(id='TEST-001', owner='a', state='done', summary='reviewed'))
        self.claim('TEST-002', 'b', 'docs/design.md')

    def test_gate_refuses_concurrent_claim(self):
        with w.gate():
            with self.assertRaisesRegex(ValueError, 'busy/stale'):
                self.claim('TEST-001', 'a', 'docs/design.md')

    def test_staged_snapshot_and_source_integrity(self):
        subprocess.run(['git', '-C', str(w.ROOT), 'add', 'docs/SOURCE_MANIFEST.json',
                        'source.pdf', '.gitignore'], check=True)
        (w.ROOT / 'source.pdf').write_bytes(b'modified reference')
        with contextlib.redirect_stdout(io.StringIO()):
            w.check(staged=True)  # Index is still original.
        with self.assertRaisesRegex(ValueError, 'Original source changed'):
            w.check()
        subprocess.run(['git', '-C', str(w.ROOT), 'add', 'source.pdf'], check=True)
        with self.assertRaisesRegex(ValueError, 'Original source changed'):
            w.check(staged=True)

    def test_private_file_and_conflict_rejected(self):
        (w.ROOT / '.env').write_text('EXAMPLE=placeholder\n')
        with self.assertRaisesRegex(ValueError, 'Private/generated'):
            w.check()
        (w.ROOT / '.env').unlink()
        (w.ROOT / 'broken.txt').write_text('<<<<<<< branch\ncontent\n')
        with self.assertRaisesRegex(ValueError, 'merge conflict'):
            w.check()


if __name__ == '__main__':
    unittest.main()
