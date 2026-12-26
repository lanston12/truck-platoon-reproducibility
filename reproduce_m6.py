"""Verify the offline archive, rerun the numerical studies and regenerate plots."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / 'TCYB_M4_Simulation.zip'
EXPECTED = '1d21a96c0d793d30797cc096f5bf3b17dfda58cd0b4acca5305139ae6e755561'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--verify-only', action='store_true', help='Check inputs and exit.')
    mode.add_argument('--timing-only', action='store_true', help='Simulate the communication schedule only.')
    args = parser.parse_args()
    if not __debug__ or os.getenv('PYTHONOPTIMIZE'):
        raise RuntimeError('Run with Python assertions enabled.')
    os.environ.update(MPLBACKEND='Agg', OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1',
                      MKL_NUM_THREADS='1', PYTHONUTF8='1')
    if not args.timing_only:
        sums = dict(line.split('  ', 1)[::-1] for line in (ROOT/'SHA256SUMS.txt').read_text().splitlines())
        if sums.get(ARCHIVE.name) != EXPECTED or len(sums) != 5:
            raise ValueError('Incorrect input manifest.')
        for key, expected in sums.items():
            if hashlib.sha256((ROOT/key).read_bytes()).hexdigest() != expected:
                raise ValueError('Input hash mismatch for '+key)
    if args.verify_only:
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(ARCHIVE) as z:
                z.extractall(tmp)
            subprocess.run([sys.executable, '-B', 'reproduce.py', '--verify-only'], cwd=tmp, check=True)
        return
    out = Path(tempfile.mkdtemp(prefix='replay-', dir=ROOT))
    print('New output directory', out, flush=True)
    if not args.timing_only:
        with zipfile.ZipFile(ARCHIVE) as z:
            z.extractall(out)
        subprocess.run([sys.executable, '-B', 'reproduce.py'], cwd=out, check=True)
    import timing
    import figures_m6
    x = timing.run(out/'timing')
    figures_m6.timing_plot(x, out)
    if not args.timing_only:
        figures_m6.offline_plots(ROOT, out)
    print('PASS.', 'Timing simulation only.' if args.timing_only else 'All offline stages.', out)


if __name__ == '__main__':
    main()
