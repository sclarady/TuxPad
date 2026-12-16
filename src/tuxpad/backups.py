"""Opt-in retention; existing backups are not removed on upgrade."""
from pathlib import Path
import hashlib, shutil, tempfile, os, datetime

def create_backup(path, root, keep=0):
    path = Path(path)
    if not path.is_file():
        return
    folder = root / hashlib.sha256(str(path.resolve()).encode()).hexdigest()
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-'))
    os.close(fd)
    try:
        shutil.copyfile(path, tmp)
    except OSError:
        Path(tmp).unlink(missing_ok=True)
        raise
    if keep > 0:
        files = sorted((f for f in folder.iterdir() if f.is_file() and not f.is_symlink()), key=lambda f: (f.stat().st_mtime_ns, f.name), reverse=True)
        for old in files[keep:]:
            old.unlink()
