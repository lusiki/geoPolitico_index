"""Rebuild the manuscript, optional Word edition and portable TeX package."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

import figures
import tables

PAPER = Path(__file__).resolve().parent
BASE = 'working-paper'


def run(cmd, cwd):
    process = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log = process.stdout.decode('utf-8', errors='replace')
    if process.returncode:
        raise RuntimeError(' '.join(cmd) + '\n' + log[-3000:])
    return log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--word', action='store_true', help='also export an editable DOCX using Pandoc')
    parser.add_argument('--source-zip', type=Path, help='optional standalone pdfLaTeX source ZIP')
    args = parser.parse_args()
    for executable in ['pdflatex','bibtex'] + (['pandoc'] if args.word else []):
        if not shutil.which(executable):
            raise SystemExit(f'Add {executable} to PATH. See paper/README.md.')
    # Stable build metadata for a fixed input vintage, independent of the local clock.
    os.environ.setdefault('SOURCE_DATE_EPOCH','1797206400')
    tables.generate()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        figures.draw(work if args.word else None)
        files = [Path(BASE+'.tex'), Path('references.bib')]
        for folder, pattern in [('figures','*.pdf'), ('tables','*.tex')]:
            files.extend(sorted(f.relative_to(PAPER) for f in (PAPER/folder).glob(pattern)))
        for file in files:
            (work/file).parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(PAPER/file, work/file)
        latex = ['pdflatex','-interaction=nonstopmode','-halt-on-error','-file-line-error',BASE+'.tex']
        run(latex, work)
        log = run(['bibtex', BASE], work)
        if 'Warning--' in log:
            raise RuntimeError(log)
        for _ in range(4):
            log = run(latex,work)
            if 'Rerun' not in log and 'undefined' not in log:
                break
        for line in log.splitlines():
            if any(k in line for k in ('Warning:', 'Overfull', 'Missing character:', 'undefined')):
                raise RuntimeError(line)
            if 'Output written' in line:
                print(line)
        if args.word:
            from word import export
            export(work,BASE)
        for suffix in ['.bbl','.pdf'] + (['.docx'] if args.word else []):
            shutil.copyfile(work/(BASE+suffix), PAPER/(BASE+suffix))
        if args.source_zip:
            files.append(Path(BASE+'.bbl'))
            with zipfile.ZipFile(args.source_zip,'w',compression=zipfile.ZIP_DEFLATED) as z:
                for file in files:
                    z.write(work/file, file.as_posix())
            print(f'Packed {len(files)} source files in {args.source_zip}')


if __name__ == '__main__':
    main()
