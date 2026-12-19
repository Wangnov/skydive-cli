"""Test each distribution in its own prefix without desktop access."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

win = os.name == 'nt'
version = json.loads(Path('package.json').read_text())['version']


def check(cmd):
    result = subprocess.check_output([str(cmd), '--version'], text=True)
    assert json.loads(result)['version'] == version, result
    print(cmd, result)


with TemporaryDirectory() as tmp:
    root = Path(tmp)
    npm = root / 'npm'
    subprocess.check_call([shutil.which('npm'), 'install', '--prefix', str(npm), '--global',
                           '--ignore-scripts', '--no-audit', str(next(Path('dist').glob('*.tgz')).resolve())])
    check(npm / ('skydive.cmd' if win else 'bin/skydive'))
    subprocess.check_call([sys.executable, '-m', 'venv', str(root / 'venv')])
    scripts = root / 'venv' / ('Scripts' if win else 'bin')
    subprocess.check_call([str(scripts / ('python.exe' if win else 'python')), '-m', 'pip', 'install',
                           '--no-index', '--find-links', 'dist', 'skydive-cli==' + version])
    check(scripts / ('skydive.exe' if win else 'skydive'))
    subprocess.check_call(['cargo', 'install', '--locked', '--path', '.', '--root', str(root / 'rust')])
    check(root / 'rust/bin' / ('skydive.exe' if win else 'skydive'))
