"""Assemble npm and platform wheels from the two CI archives."""
import os
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

source = Path(sys.argv[1])
dest = Path('native')
dest.mkdir(exist_ok=True)
with tarfile.open(source / 'skydive-macos-universal.tar.gz') as archive:
    mac = archive.extractfile('skydive').read()
with zipfile.ZipFile(source / 'skydive-windows-x64.zip') as archive:
    win = archive.read('skydive.exe')
(dest / 'skydive').write_bytes(mac)
(dest / 'skydive').chmod(0o755)
(dest / 'skydive.exe').write_bytes(win)
for platform, name, data in [('macosx_14_0_universal2', 'skydive', mac), ('win_amd64', 'skydive.exe', win)]:
    subprocess.run([sys.executable, '-m', 'build', '--wheel'], check=True,
                   env=dict(os.environ, SKYDIVE_WHEEL=platform))
    with zipfile.ZipFile(next(Path('dist').glob('*-' + platform + '.whl'))) as whl:
        assert whl.read('skydive_cli/' + name) == data
        assert whl.read('skydive_cli/SKILL.md') == Path('skills/skydive/SKILL.md').read_bytes()
subprocess.run(['npm', 'pack', '--pack-destination', 'dist'], check=True)
