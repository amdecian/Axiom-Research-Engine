"""Run the historical bootstrap and current offline release checks.

This produces local platform evidence only; it does not approve a release.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    commands = [
        ['scripts/qualify_historical_bootstrap.py'],
        ['scripts/hosted.py', '--profile', 'quick'],
        ['scripts/hosted.py', '--profile', 'loop-replay'],
        ['scripts/hosted.py', '--profile', 'portal-check'],
    ]
    for args in commands:
        print('Release check:', ' '.join(args), flush=True)
        subprocess.run([sys.executable, '-B', *args], cwd=ROOT, check=True)
    print('Local release checks passed; review and other platforms remain separate.', flush=True)


if __name__ == '__main__':
    main()
