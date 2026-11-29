"""Recheck the immutable public bootstrap on its original Git revision.

This verifies historical evidence only. Qualify the current checkout separately.
Requires the pinned commit in the local Git object database and a Git executable.
"""
import io
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
REVISION = '5a33f863cf922d9eaa6f8acdcb2809e5ffee3d5a'
PATHS = ('axiom', 'scripts/qualify_bootstrap.py',
         'research/bootstrap/replay-approval.json', 'research/plans/adaptive-sat.json',
         'evidence/loop-report.json', 'evidence/loop-replay.json')


def main():
    archive = subprocess.run(['git', 'archive', '--format=tar', REVISION, '--', *PATHS],
                             cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout
    with tempfile.TemporaryDirectory(prefix='axiom-historical-bootstrap-') as temp:
        root = Path(temp)
        with tarfile.open(fileobj=io.BytesIO(archive), mode='r:') as tar:
            total = 0
            for member in tar:
                path = PurePosixPath(member.name)
                if path.is_absolute() or '..' in path.parts or '\\' in member.name:
                    raise ValueError('unsafe archive path')
                if member.isdir():
                    continue
                if not member.isfile() or member.size > 5_000_000:
                    raise ValueError('unsupported archive entry')
                total += member.size
                if total > 20_000_000:
                    raise ValueError('historical archive too large')
                target = root.joinpath(*path.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                source = tar.extractfile(member)
                if source is None:
                    raise ValueError('missing archive content')
                target.write_bytes(source.read())
        print('Historical bootstrap revision:', REVISION, flush=True)
        subprocess.run([sys.executable, '-B', 'scripts/qualify_bootstrap.py'],
                       cwd=root, check=True)
        print('Historical bootstrap passed; qualify current source separately.', flush=True)


if __name__ == '__main__':
    main()
