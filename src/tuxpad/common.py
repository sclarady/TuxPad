import sys, os, json, re, tempfile, difflib, hashlib, secrets, string, base64, subprocess, datetime, shutil, urllib.parse, xml.dom.minidom
from PyQt6.QtCore import QProcess, QUrl
import threading, queue, stat, time
from PyQt6.QtGui import QDesktopServices, QFileSystemModel
from pathlib import Path
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction, QFont, QKeySequence, QColor, QIcon
from PyQt6.QtWidgets import *
from PyQt6 import Qsci
ROOT = Path.home() / '.local/share/tuxpad'
ROOT.mkdir(parents=True, exist_ok=True, mode=448)
STATE = ROOT / 'session.json'
OLD = Path.home() / '.local/share/clearpad/session.json'
if not STATE.exists() and OLD.is_file():
    import shutil
    shutil.copyfile(OLD, STATE)
    STATE.chmod(384)
LEX = {'.py': 'Python', '.sh': 'Bash', '.json': 'JSON', '.xml': 'XML', '.html': 'HTML', '.css': 'CSS', '.js': 'JavaScript', '.cpp': 'CPP', '.c': 'CPP', '.h': 'CPP', '.sql': 'SQL', '.md': 'Markdown', '.yaml': 'YAML', '.yml': 'YAML', '.ini': 'Properties', '.java': 'Java', '.php': 'HTML', '.rs': 'Rust'}

def atomic(path, text, encoding='utf-8'):
    path = Path(path)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix='.tuxpad-')
    try:
        with os.fdopen(fd, 'w', encoding=encoding, newline='') as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        if path.exists():
            os.chmod(tmp, path.stat().st_mode & 511)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def scan_duplicates(root, stop, progress):
    groups = {}
    errors = 0
    count = 0
    last = 0

    def onerror(exc):
        nonlocal errors
        errors += 1
    for directory, dirs, files in os.walk(root, onerror=onerror, followlinks=False):
        if stop.is_set():
            return None
        for name in files:
            if stop.is_set():
                return None
            f = Path(directory) / name
            try:
                st = f.lstat()
                if stat.S_ISREG(st.st_mode):
                    groups.setdefault(st.st_size, []).append(f)
                    count += 1
            except OSError:
                errors += 1
            if time.monotonic() - last > 0.2:
                progress((f'Discovering files: {count:,}', 0, 0))
                last = time.monotonic()
    candidates = [(size, fs) for size, fs in groups.items() if len(fs) > 1]
    total = sum((len(fs) for _, fs in candidates))
    done = 0
    matches = {}
    for size, fs in candidates:
        for f in fs:
            if stop.is_set():
                return None
            try:
                h = hashlib.sha256()
                with os.fdopen(os.open(f, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
                    before = os.fstat(stream.fileno())
                    if not stat.S_ISREG(before.st_mode) or before.st_size != size:
                        raise OSError('File changed')
                    while True:
                        if stop.is_set():
                            return None
                        chunk = stream.read(1024 * 1024)
                        if not chunk:
                            break
                        h.update(chunk)
                        if time.monotonic() - last > 0.2:
                            progress((f'Checking {done:,} of {total:,} candidates: {f.name}', done, total))
                            last = time.monotonic()
                    after = os.fstat(stream.fileno())
                    if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_size, after.st_mtime_ns, after.st_ctime_ns):
                        raise OSError('File changed')
                matches.setdefault((size, h.hexdigest()), []).append(str(f))
            except OSError:
                errors += 1
            done += 1
            if time.monotonic() - last > 0.2:
                progress((f'Checked {done:,} of {total:,} candidates', done, total))
                last = time.monotonic()
    duplicates = [v for v in matches.values() if len(v) > 1]
    return f'Duplicate groups: {len(duplicates)}\nFiles scanned: {count}\nUnreadable or changed files: {errors}\n\n' + ('\n\n'.join(('\n'.join(v) for v in duplicates)) or 'No duplicates found.')
from diagnostics import logger
from version import TITLE
