"""TuxPad tools operations."""
from common import *

def console(self):
    w = QWidget()
    layout = QVBoxLayout(w)
    out = QPlainTextEdit()
    out.setReadOnly(True)
    cmd = QLineEdit()
    cmd.setPlaceholderText('Enter shell command')
    layout.addWidget(out)
    layout.addWidget(cmd)
    proc = QProcess(w)
    proc.setWorkingDirectory(self.directory())
    proc.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
    proc.readyReadStandardOutput.connect(lambda: out.appendPlainText(bytes(proc.readAllStandardOutput()).decode(errors='replace')))

    def run():
        if proc.state() != QProcess.ProcessState.NotRunning:
            return
        c = cmd.text()
        cmd.clear()
        out.appendPlainText('$ ' + c)
        proc.start('/bin/bash', ['-c', c])
    cmd.returnPressed.connect(run)
    stop = QPushButton('Stop command')
    stop.clicked.connect(proc.kill)
    layout.addWidget(stop)
    self.dock('Command console (non-interactive)', w)

def git(self, args):
    try:
        r = subprocess.run(['git', '-C', self.directory()] + args, capture_output=True, text=True, timeout=10)
        self.new(r.stdout + r.stderr)
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Git', str(ex))

def checksum(self):
    p, _ = QFileDialog.getOpenFileName(self, 'File checksum')
    if not p:
        return
    try:
        h = hashlib.sha256()
        with open(p, 'rb') as f:
            for b in iter(lambda: f.read(1048576), b''):
                h.update(b)
        self.new(f'SHA-256: {h.hexdigest()}\nFile: {p}\n')
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Checksum', str(ex))

def password(self):
    n, ok = QInputDialog.getInt(self, 'Password generator', 'Length', 24, 12, 256)
    if ok:
        s = ''.join((secrets.choice(string.ascii_letters + string.digits + '!@#$%^&*_-+=') for _ in range(n)))
        d = QDialog(self)
        d.setWindowTitle('Generated password')
        l = QVBoxLayout(d)
        field = QLineEdit(s)
        field.setReadOnly(True)
        l.addWidget(field)
        b = QPushButton('Copy to clipboard')
        b.clicked.connect(lambda: QApplication.clipboard().setText(s))
        l.addWidget(b)
        d.exec()

def hexview(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Hex viewer (first 1 MiB)')
    if not p:
        return
    try:
        with open(p, 'rb') as f:
            b = f.read(1048576)
        e = self.new('\n'.join((f'{i:08x}  ' + b[i:i + 16].hex(' ') for i in range(0, len(b), 16))))
        e.setReadOnly(True)
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Hex viewer', str(ex))

def duplicates(self):
    p = QFileDialog.getExistingDirectory(self, 'Scan folder for duplicates')
    if not p:
        return
    d = QDialog(self)
    d.setWindowTitle('Duplicate file finder')
    d.resize(700, 240)
    layout = QVBoxLayout(d)
    label = QLabel('Discovering files…')
    label.setWordWrap(True)
    layout.addWidget(label)
    bar = QProgressBar()
    bar.setRange(0, 0)
    layout.addWidget(bar)
    cancel = QPushButton('Cancel scan')
    layout.addWidget(cancel)
    stop = threading.Event()
    messages = queue.Queue()

    def cancel_scan():
        stop.set()
        cancel.setEnabled(False)
        label.setText('Cancelling…')
    cancel.clicked.connect(cancel_scan)
    d.rejected.connect(stop.set)

    def worker():
        try:
            messages.put(('done', scan_duplicates(p, stop, lambda msg: messages.put(('progress', msg)))))
        except Exception as ex:
            logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
            messages.put(('error', str(ex)))

    def poll():
        while True:
            try:
                kind, value = messages.get_nowait()
            except queue.Empty:
                return
            if kind == 'progress':
                if not stop.is_set():
                    msg, done, total = value
                    label.setText(msg)
                    bar.setRange(0, total)
                    bar.setValue(done)
            else:
                timer.stop()
                d.accept()
                if kind == 'error':
                    QMessageBox.warning(self, 'Duplicate scan', value)
                elif not stop.is_set():
                    self.new(value)
                return
    timer = QTimer(d)
    timer.timeout.connect(poll)
    timer.start(100)
    threading.Thread(target=worker, daemon=True).start()
    d.exec()
    timer.stop()
    stop.set()

def verifyhash(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Verify file')
    if not p:
        return
    s, ok = QInputDialog.getText(self, 'Verify SHA-256', 'Expected checksum')
    if ok:
        try:
            with open(p, 'rb') as f:
                h = hashlib.file_digest(f, 'sha256').hexdigest()
            QMessageBox.information(self, 'Verification', ('MATCH' if h == s.strip().lower() else 'MISMATCH') + '\n' + h)
        except Exception as ex:
            logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
            QMessageBox.warning(self, 'Verification', str(ex))

def recovertext(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Inspect damaged file')
    if not p:
        return
    try:
        with open(p, 'rb') as f:
            b = f.read(32 * 1024 * 1024)
        a = [x.decode('ascii') for x in re.findall(b'[\\x20-\\x7e]{6,}', b)]
        u = [x.decode('utf-16le') for x in re.findall(b'(?:[\\x20-\\x7e]\\x00){6,}', b)]
        self.new('ASCII fragments:\n' + '\n'.join(a) + '\n\nUTF-16LE fragments:\n' + '\n'.join(u), modified=True)
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Recovery', str(ex))

def terminal(self):
    from terminal import launch
    try:
        launch(self.directory())
    except OSError as ex:
        logger.exception('Terminal launch failed')
        QMessageBox.warning(self, 'Terminal', str(ex))

def capture(self, e, *a):
    if self.record is None or self.playing or e is not self.record[0] or (len(a) < 4):
        return
    pos, typ, txt, length = a[:4]
    if typ & 3:
        if txt is None:
            return
        self.record[2].append([pos - self.record[1], typ & 3, bytes(txt).hex() if not isinstance(txt, str) else txt.encode().hex(), length])

def startmacro(self):
    e = self.ed()
    if e and e not in self.secure:
        self.record = [e, e.SendScintilla(e.SCI_GETCURRENTPOS), []]
        self.statusBar().showMessage('Recording text edits')

def stopmacro(self):
    if self.record is None:
        return
    steps = self.record[2]
    self.record = None
    p, _ = QFileDialog.getSaveFileName(self, 'Save edit macro', str(ROOT / 'macro.json'), 'JSON (*.json)')
    if p:
        atomic(p, json.dumps(steps))

def playmacro(self):
    e = self.ed()
    if not e or e.isReadOnly() or self.record is not None:
        return
    p, _ = QFileDialog.getOpenFileName(self, 'Open edit macro', str(ROOT), 'JSON (*.json)')
    if not p:
        return
    try:
        steps = json.loads(Path(p).read_text())
        base = e.SendScintilla(e.SCI_GETCURRENTPOS)
        data = e.text().encode()
        plan = []
        for offset, typ, h, n in steps:
            pos = base + offset
            b = bytes.fromhex(h)
            if not 0 <= pos <= len(data) or typ not in (1, 2) or n != len(b):
                raise ValueError('Invalid macro position or edit')
            if typ == 2 and data[pos:pos + n] != b:
                raise ValueError('Macro deletion does not match target text')
            data = data[:pos] + (b if typ == 1 else b'') + data[pos + (n if typ == 2 else 0):]
            data.decode()
            plan.append((pos, typ, b, n))
        e.beginUndoAction()
        self.playing = True
        try:
            for pos, typ, b, n in plan:
                e.SendScintilla(e.SCI_SETTARGETSTART, pos)
                e.SendScintilla(e.SCI_SETTARGETEND, pos + (n if typ == 2 else 0))
                v = b if typ == 1 else b''
                e.SendScintilla(e.SCI_REPLACETARGET, len(v), v)
        finally:
            e.endUndoAction()
            self.playing = False
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Macro', str(ex))

def smartpaste(self):
    e = self.ed()
    if not e or e.isReadOnly():
        return
    s = QApplication.clipboard().text()
    try:
        s = json.dumps(json.loads(s), indent=4, ensure_ascii=False)
    except ValueError:
        if s.lstrip().startswith('<'):
            try:
                s = xml.dom.minidom.parseString(s).toprettyxml(indent='  ')
            except Exception:
                logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
                pass
    e.replaceSelectedText(s)

def customscript(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Choose trusted script', '', 'Scripts (*.py *.sh)')
    if not p:
        return
    if QMessageBox.question(self, 'Run script', f'Execute {p} with your user permissions?') != QMessageBox.StandardButton.Yes:
        return
    from terminal import launch
    try:
        launch(self.directory(), [sys.executable if p.endswith('.py') else '/bin/bash', p])
    except OSError as ex:
        logger.exception('Script launch failed')
        QMessageBox.warning(self, 'Run script', str(ex))

def task(self, title, fn):
    d = QProgressDialog('Working…', 'Cancel', 0, 0, self)
    d.setWindowTitle(title)
    d.setWindowModality(Qt.WindowModality.WindowModal)
    stop = threading.Event()
    q = queue.Queue()
    result = []

    def work():
        try:
            q.put((True, fn(stop)))
        except Exception as ex:
            logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
            q.put((False, str(ex)))

    def poll():
        try:
            result.append(q.get_nowait())
        except queue.Empty:
            return
        d.accept()
    timer = QTimer(d)
    timer.timeout.connect(poll)
    timer.start(100)
    threading.Thread(target=work, daemon=True).start()
    d.exec()
    stop.set()
    timer.stop()
    if result:
        ok, v = result[0]
        if ok:
            return v
        QMessageBox.warning(self, title, v)

def preview(self, title, lines):
    d = QDialog(self)
    d.setWindowTitle(title)
    d.resize(800, 500)
    l = QVBoxLayout(d)
    v = QPlainTextEdit('\n'.join(lines))
    v.setReadOnly(True)
    l.addWidget(v)
    b = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    b.accepted.connect(d.accept)
    b.rejected.connect(d.reject)
    l.addWidget(b)
    return bool(d.exec())

def batchrename(self):
    paths, _ = QFileDialog.getOpenFileNames(self, 'Select files to rename')
    if not paths:
        return
    a, ok = QInputDialog.getText(self, 'Rename', 'Literal filename text')
    if not ok or not a:
        return
    b, ok = QInputDialog.getText(self, 'Rename', 'Replacement')
    if not ok or '/' in b or '\x00' in b:
        return
    pairs = []
    targets = set()
    opened = {str(Path(e.path).resolve()) for t in self.groups for i in range(t.count()) for e in [t.widget(i)] if e.path}
    for s in paths:
        p = Path(s)
        name = p.name.replace(a, b)
        if name == p.name:
            continue
        if name in ('', '.', '..'):
            return
        q = p.with_name(name)
        if os.path.lexists(q) or q in targets or p.is_symlink() or (str(p.resolve()) in opened):
            return QMessageBox.warning(self, 'Rename', 'Collision, symlink or open document; close files first.')
        targets.add(q)
        pairs.append((p, q))
    if not pairs or not self.preview('Confirm rename', [f'{p} → {q.name}' for p, q in pairs]):
        return

    def run(stop):
        report = []
        for p, q in pairs:
            if stop.is_set():
                break
            try:
                os.link(p, q, follow_symlinks=False)
                try:
                    p.unlink()
                except OSError:
                    q.unlink()
                    raise
                report.append(f'{p} → {q}')
            except OSError as ex:
                report.append(f'{p}: {ex}')
        return '\n'.join(report)
    r = self.task('Renaming files', run)
    if r:
        self.new(r)

def open_document(parent, path, title, web=''):
    """Open a PDF in the user's default viewer; explain where it is if that is not possible."""
    ok = Path(path).is_file() and QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))
    if not ok:
        logger.warning('Could not open %s', path)
        extra = f'\n\nYou can also read it at:\n{web}' if web else ''
        QMessageBox.information(parent, title, f'The {title.lower()} could not be opened automatically.\n\nThe PDF is saved at:\n{path}{extra}')
    return ok

def userguide(self):
    from version import USER_GUIDE_PDF
    open_document(self, USER_GUIDE_PDF, 'User guide')

def about(self):
    """About window: logo, version, developer, copyright and links to the user guide and license PDFs."""
    import html
    from PyQt6.QtGui import QPalette
    from version import VERSION, LICENSE_NAME, LICENSE_PDF, LICENSE_URL, USER_GUIDE_PDF
    from appearance import _readable
    info = about_info()
    d = QDialog(self)
    d.setWindowTitle('About TuxPad')
    d.setMinimumWidth(540)
    link = _readable(QColor('#2676c5'), d.palette().color(QPalette.ColorRole.Window)).name()
    esc = html.escape
    parts = [
        '<p style="font-size:22pt;font-weight:bold;margin:0">TuxPad</p>',
        f'<p style="margin:2px 0 10px 0">Version {esc(VERSION)}</p>',
        f'<p>{esc(info["description"])}<br>'
        f'<a style="color:{link}" href="guide:pdf">Open the user guide (PDF)</a></p>',
        f'<p><b>Developer:</b> {esc(info["developer"])}<br>{esc(info["copyright"])}',
    ]
    if info['website']:
        parts.append(f'<br><b>Website:</b> <a style="color:{link}" href="{esc(info["website"], quote=True)}">{esc(info["website"])}</a>')
    parts.append('</p>')
    parts.append(
        f'<p><b>License:</b> {esc(LICENSE_NAME)}.<br>'
        'TuxPad is free software: you may use, share and change it. It comes with no warranty.<br>'
        f'<a style="color:{link}" href="license:pdf">View the full license (PDF)</a> &nbsp;|&nbsp; '
        f'<a style="color:{link}" href="{esc(LICENSE_URL, quote=True)}">gnu.org</a></p>')
    text = QLabel(''.join(parts))
    text.setTextFormat(Qt.TextFormat.RichText)
    text.setWordWrap(True)
    text.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
    text.setOpenExternalLinks(False)

    def clicked(href):
        if href == 'guide:pdf':
            open_document(d, USER_GUIDE_PDF, 'User guide')
        elif href == 'license:pdf':
            open_document(d, LICENSE_PDF, 'License', LICENSE_URL)
        elif href.startswith(('https://', 'http://')):
            QDesktopServices.openUrl(QUrl(href))

    text.linkActivated.connect(clicked)
    logo = QLabel()
    logo.setPixmap(QIcon('/usr/share/icons/hicolor/128x128/apps/tuxpad.png').pixmap(112, 112))
    logo.setAlignment(Qt.AlignmentFlag.AlignTop)
    row = QHBoxLayout()
    row.addWidget(logo)
    row.addSpacing(12)
    row.addWidget(text, 1)
    lay = QVBoxLayout(d)
    lay.addLayout(row)
    close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
    close.rejected.connect(d.reject)
    lay.addWidget(close)
    d.exec()

def overview(self):
    e = self.ed()
    if not e:
        return
    v = Qsci.QsciScintilla()
    v.setReadOnly(True)
    v.setFont(QFont('Monospace', 5))
    v.setText(e.text())
    v.setMarginWidth(0, 0)
    v.setMarginWidth(1, 0)
    v.setMarginWidth(2, 0)
    d = self.dock('Overview (current document)', v, Qt.DockWidgetArea.RightDockWidgetArea)
    d.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    d.resize(180, 500)
    timer = QTimer(d)
    timer.setSingleShot(True)
    timer.setInterval(400)

    def refresh():
        v.blockSignals(True)
        v.setText(e.text())
        v.blockSignals(False)
    timer.timeout.connect(refresh)
    e.textChanged.connect(timer.start)
    e.destroyed.connect(d.close)

    def jump(line, col):
        e.setCursorPosition(line, 0)
        e.ensureLineVisible(line)
    v.cursorPositionChanged.connect(jump)

def metadata(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Inspect file')
    if not p:
        return
    try:
        import pwd, grp, mimetypes
        s = os.stat(p)
        self.new(f'Path: {p}\nSize: {s.st_size:,} bytes\nPermissions: {stat.filemode(s.st_mode)} ({stat.S_IMODE(s.st_mode):04o})\nOwner: {pwd.getpwuid(s.st_uid).pw_name}\nGroup: {grp.getgrgid(s.st_gid).gr_name}\nModified: {datetime.datetime.fromtimestamp(s.st_mtime)}\nAccessed: {datetime.datetime.fromtimestamp(s.st_atime)}\nMIME guess: {mimetypes.guess_type(p)[0]}\n')
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Metadata', str(ex))

def detect_encoding(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Detect encoding')
    if not p:
        return

    def work(stop):
        import codecs
        with open(p, 'rb') as f:
            b = f.read(1024 * 1024)
        for bom, enc in [(codecs.BOM_UTF32_LE, 'UTF-32 LE'), (codecs.BOM_UTF32_BE, 'UTF-32 BE'), (codecs.BOM_UTF8, 'UTF-8 BOM'), (codecs.BOM_UTF16_LE, 'UTF-16 LE'), (codecs.BOM_UTF16_BE, 'UTF-16 BE')]:
            if b.startswith(bom):
                return enc + ' (BOM)'
        if b'\x00' in b:
            return 'Binary or BOM-less wide-character text; uncertain'
        if b.isascii():
            return 'ASCII-compatible sample; exact encoding uncertain'
        try:
            codecs.getincrementaldecoder('utf-8')().decode(b, final=False)
            return 'Likely UTF-8'
        except UnicodeError:
            return 'Not valid UTF-8 in sample; legacy encoding uncertain'
    r = self.task('Detect encoding', work)
    if r:
        QMessageBox.information(self, 'Encoding estimate', r + '\nBased on first 1 MiB.')

def largeview(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Open large text file')
    if not p:
        return
    d = QDialog(self)
    d.setWindowTitle('Paged text viewer — ' + p)
    d.resize(900, 650)
    l = QVBoxLayout(d)
    v = QPlainTextEdit()
    v.setReadOnly(True)
    l.addWidget(v)
    row = QHBoxLayout()
    l.addLayout(row)
    prev = QPushButton('Previous')
    nxt = QPushButton('Next')
    info = QLabel()
    row.addWidget(prev)
    row.addWidget(nxt)
    row.addWidget(info)
    page = [0]
    size = 256 * 1024

    def show():
        try:
            with open(p, 'rb') as f:
                f.seek(page[0] * size)
                b = f.read(size)
            v.setPlainText(b.decode('utf-8', errors='replace'))
            info.setText(f'Byte offset {page[0] * size:,} / {os.path.getsize(p):,}')
            prev.setEnabled(page[0] > 0)
            nxt.setEnabled((page[0] + 1) * size < os.path.getsize(p))
        except OSError as ex:
            info.setText(str(ex))

    def move(n):
        page[0] += n
        show()
    prev.clicked.connect(lambda: move(-1))
    nxt.clicked.connect(lambda: move(1))
    show()
    d.exec()

def logmonitor(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Monitor log file')
    if not p:
        return
    v = QPlainTextEdit()
    v.setReadOnly(True)
    v.setMaximumBlockCount(10000)
    d = self.dock('Live log — ' + Path(p).name, v)
    d.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
    timer = QTimer(d)
    offset = [None]
    identity = [None]

    def tick():
        try:
            with open(p, 'rb') as f:
                s = os.fstat(f.fileno())
                key = (s.st_dev, s.st_ino)
                if offset[0] is None:
                    offset[0] = max(0, s.st_size - 65536)
                elif identity[0] != key or s.st_size < offset[0]:
                    offset[0] = 0
                    v.appendPlainText('[Log rotated or truncated]')
                identity[0] = key
                f.seek(offset[0])
                b = f.read(65536)
                offset[0] = f.tell()
            if b:
                v.moveCursor(__import__('PyQt6.QtGui', fromlist=['QTextCursor']).QTextCursor.MoveOperation.End)
                v.insertPlainText(b.decode('utf-8', errors='replace'))
                v.ensureCursorVisible()
        except OSError as ex:
            self.statusBar().showMessage(str(ex))
    timer.timeout.connect(tick)
    timer.start(1000)
    tick()

def csv_editor(self):
    import csv, io
    e = self.ed()
    if not e or e.isReadOnly():
        return
    try:
        rows = list(csv.reader(io.StringIO(e.text(), newline=''), strict=True))
    except csv.Error as ex:
        return QMessageBox.warning(self, 'CSV', str(ex))
    if not rows:
        return
    d = QDialog(self)
    d.setWindowTitle('CSV editor (comma separated)')
    d.resize(900, 600)
    l = QVBoxLayout(d)
    t = QTableWidget(len(rows), max(map(len, rows)))
    l.addWidget(t)
    for i, r in enumerate(rows):
        for j, x in enumerate(r):
            t.setItem(i, j, QTableWidgetItem(x))
    b = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    l.addWidget(b)
    b.accepted.connect(d.accept)
    b.rejected.connect(d.reject)
    if d.exec():
        out = io.StringIO(newline='')
        w = csv.writer(out, lineterminator='\r\n' if '\r\n' in e.text() else '\n')
        for i in range(t.rowCount()):
            n = max(len(rows[i]), max((j + 1 for j in range(t.columnCount()) if t.item(i, j) is not None), default=0))
            w.writerow([t.item(i, j).text() if t.item(i, j) else '' for j in range(n)])
        e.beginUndoAction()
        e.selectAll()
        e.replaceSelectedText(out.getvalue())
        e.endUndoAction()

def hexedit(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Open binary file')
    if not p:
        return

    def read(stop):
        with open(p, 'rb') as f:
            chunks = []
            while not stop.is_set():
                b = f.read(1048576)
                if not b:
                    return b''.join(chunks).hex(' ')
                chunks.append(b)
    data = self.task('Read binary file', read)
    if data is None:
        return
    d = QDialog(self)
    d.setWindowTitle('Hex editor — Save a copy')
    d.resize(900, 600)
    l = QVBoxLayout(d)
    v = QPlainTextEdit(data)
    l.addWidget(v)
    row = QHBoxLayout()
    l.addLayout(row)
    find = QLineEdit()
    find.setPlaceholderText('Find hex bytes (e.g. ff 00)')
    row.addWidget(find)
    b = QPushButton('Find next')
    row.addWidget(b)
    save = QPushButton('Save binary copy')
    row.addWidget(save)

    def search():
        try:
            q = bytes.fromhex(find.text()).hex(' ')
        except ValueError:
            return QMessageBox.warning(d, 'Hex', 'Invalid hex')
        if q and (not v.find(q)):
            QMessageBox.information(d, 'Hex', 'No further match')

    def write():
        try:
            raw = bytes.fromhex(v.toPlainText())
        except ValueError as ex:
            return QMessageBox.warning(d, 'Hex', str(ex))
        dest, _ = QFileDialog.getSaveFileName(d, 'Save binary copy', p + '.edited')
        if not dest:
            return
        if Path(dest).resolve() == Path(p).resolve():
            return QMessageBox.warning(d, 'Hex', 'Choose a different file to preserve the original.')
        try:
            with open(dest, 'xb') as f:
                f.write(raw)
            QMessageBox.information(d, 'Hex', 'Binary copy saved.')
        except OSError as ex:
            QMessageBox.warning(d, 'Hex', str(ex))
    b.clicked.connect(search)
    save.clicked.connect(write)
    d.exec()

def commands(self):
    commands = self.settings.setdefault('commands', {})
    d = QDialog(self)
    d.setWindowTitle('Saved commands')
    d.resize(650, 400)
    l = QVBoxLayout(d)
    items = QListWidget()
    l.addWidget(items)
    items.addItems(sorted(commands))
    name = QLineEdit()
    name.setPlaceholderText('Command name')
    cmd = QLineEdit()
    cmd.setPlaceholderText('Bash command')
    l.addWidget(name)
    l.addWidget(cmd)

    def select(item):
        name.setText(item.text())
        cmd.setText(commands[item.text()])
    items.itemClicked.connect(select)

    def store():
        if name.text().strip() and cmd.text().strip():
            commands[name.text().strip()] = cmd.text()
            self.persist()
            items.clear()
            items.addItems(sorted(commands))

    def remove():
        if items.currentItem():
            commands.pop(items.currentItem().text(), None)
            self.persist()
            items.clear()
            items.addItems(sorted(commands))

    def run():
        from terminal import launch
        if cmd.text() and QMessageBox.question(d, 'Execute command?', cmd.text()) == QMessageBox.StandardButton.Yes:
            try:
                launch(self.directory(), ['/bin/bash', '-c', cmd.text()])
            except OSError as ex:
                logger.exception('Command launch failed')
                QMessageBox.warning(d, 'Commands', str(ex))
    for label, fn in [('Save command', store), ('Delete selected', remove), ('Run command', run)]:
        b = QPushButton(label)
        b.clicked.connect(fn)
        l.addWidget(b)
    d.exec()

def backup_manager(self):
    days, ok = QInputDialog.getInt(self, 'Backup manager', 'Delete backups older than this many days (manual cleanup only)', 90, 1, 36500)
    if not ok:
        return
    cutoff = time.time() - days * 86400

    def scan(stop):
        return [p for p in (ROOT / 'versions').glob('*/*') if not stop.is_set() and (not p.is_symlink()) and p.is_file() and (p.stat().st_mtime < cutoff)]
    files = self.task('Find old backups', scan)
    if not files:
        return QMessageBox.information(self, 'Backups', 'No matching backups or scan cancelled.')
    if not self.preview('Permanently delete these backups?', [str(p) for p in files]):
        return

    def clean(stop):
        count = 0
        errors = []
        for p in files:
            if stop.is_set():
                break
            try:
                if not p.is_symlink() and p.stat().st_mtime < cutoff:
                    p.unlink()
                    count += 1
            except OSError as ex:
                errors.append(str(ex))
        return f'Deleted {count} backups.\n' + '\n'.join(errors)
    r = self.task('Clean backups', clean)
    if r:
        QMessageBox.information(self, 'Backups', r)


def about_info():
    """Built-in project details, optionally extended or overridden by ~/.config/tuxpad/about.json."""
    from version import DEVELOPER, COPYRIGHT
    defaults = {'description': 'Native Linux text editor and productivity toolkit.', 'developer': DEVELOPER, 'copyright': COPYRIGHT, 'website': ''}
    path = Path(os.environ.get('XDG_CONFIG_HOME', Path.home()/'.config')) / 'tuxpad/about.json'
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            atomic(path, json.dumps(defaults, indent=4))
        values = json.loads(path.read_text())
        info = {k: str(values.get(k) or v).strip() for k, v in defaults.items()}
    except (OSError, ValueError, AttributeError):
        logger.exception('About configuration failed')
        info = dict(defaults)
    if info['website'] and not info['website'].lower().startswith(('http://', 'https://')):
        info['website'] = ''
    return info

def backup_preferences(self):
    keep, ok = QInputDialog.getInt(self, 'Backup preferences', 'Keep last N versions per document (0 = unlimited). Applies on subsequent saves; older versions may be deleted.', int(self.settings.get('backup_keep', 0)), 0, 10000)
    if ok and (keep == 0 or QMessageBox.question(self, 'Enable pruning?', 'Older backups will be permanently deleted on subsequent saves. Continue?') == QMessageBox.StandardButton.Yes):
        self.settings['backup_keep'] = keep
        self.persist()

def diagnostics(self):
    from diagnostics import LOG_DIR
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(LOG_DIR)))
