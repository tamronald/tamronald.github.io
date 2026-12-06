"""Regression checks for generated hosting output; standard library only."""
import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import stat
import unittest
from unittest.mock import patch

import build


class HostingOutputTests(unittest.TestCase):
    def test_restage_removes_deleted_files_and_preserves_source(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            for name in ['index.html', '.nojekyll', 'assets/nested/current.bin',
                         'projects/current.html']:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'current\x00content')
            source = {p.relative_to(root): p.read_bytes()
                      for p in root.rglob('*') if p.is_file()}
            with patch.object(build, 'ROOT', root), contextlib.redirect_stdout(io.StringIO()):
                build.stage_dist()
                for name in ['assets/removed/nested.txt', 'projects/deleted.html']:
                    path = root / 'dist' / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text('obsolete', encoding='utf-8')
                    path.chmod(stat.S_IREAD)
                (root / 'dist/assets/removed').chmod(stat.S_IREAD | stat.S_IEXEC)
                (root / 'dist/assets/nested/current.bin').write_bytes(b'old')
                build.stage_dist()
            staged = {p.relative_to(root / 'dist'): p.read_bytes()
                      for p in (root / 'dist').rglob('*') if p.is_file()}
            self.assertEqual(staged, source)
            self.assertFalse((root / 'dist/assets/removed').exists())
            self.assertEqual({name: (root / name).read_bytes() for name in source}, source)

    def test_redirected_output_is_rejected_before_writing(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            for name in ['dist', 'dist/assets', 'dist/projects']:
                with self.subTest(directory=name), patch.object(build, 'ROOT', root):
                    original_resolve = Path.resolve

                    def redirected(path, *args, **kwargs):
                        if path == root / name:
                            return root / 'source'
                        return original_resolve(path, *args, **kwargs)

                    with patch.object(Path, 'resolve', redirected):
                        with self.assertRaisesRegex(ValueError, 'must not redirect'):
                            build.stage_dist()
                    self.assertFalse((root / 'dist').exists())


if __name__ == '__main__':
    unittest.main()
