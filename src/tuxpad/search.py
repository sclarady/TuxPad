"""TuxPad search operations."""
from common import *

def finddialog(self):
    if not self.ed():
        return
    d = QDialog(self)
    d.setWindowTitle('Find / Replace')
    f = QFormLayout(d)
    q = QLineEdit(self.ed().selectedText() or self.lastfind)
    r = QLineEdit()
    rx = QCheckBox()
    case = QCheckBox()
    f.addRow('Find', q)
    f.addRow('Replace', r)
    f.addRow('Regular expression', rx)
    f.addRow('Match case', case)

    def find():
        self.lastfind = q.text()
        self.findopts = (rx.isChecked(), case.isChecked())
        self.nextfind()

    def replace():
        e = self.ed()
        try:
            pattern = q.text() if rx.isChecked() else re.escape(q.text())
            flags = 0 if case.isChecked() else re.I
            if not q.text():
                return
            s, n = re.subn(pattern, r.text() if rx.isChecked() else lambda _: r.text(), e.text(), flags=flags)
            e.beginUndoAction()
            e.selectAll()
            e.replaceSelectedText(s)
            e.endUndoAction()
            QMessageBox.information(d, 'Replace', f'{n} replacements')
        except re.error as ex:
            QMessageBox.warning(d, 'Invalid expression', str(ex))
    for title, fn in [('Find next', find), ('Replace all', replace)]:
        b = QPushButton(title)
        b.clicked.connect(fn)
        f.addRow(b)
    d.exec()

def nextfind(self):
    if self.lastfind and self.ed():
        rx, case = getattr(self, 'findopts', (False, False))
        self.ed().findFirst(self.lastfind, rx, case, False, True)

def goto(self):
    e = self.ed()
    if e:
        n, ok = QInputDialog.getInt(self, 'Go to line', 'Line', 1, 1, max(1, e.lines()))
        if ok:
            e.setCursorPosition(n - 1, 0)
            e.ensureLineVisible(n - 1)

def search_many(self, disk):
    q, ok = QInputDialog.getText(self, 'Search', 'Literal text (case insensitive)')
    if not ok or not q:
        return
    results = QListWidget()
    self.dock('Search results', results)

    def scan(name, s, e=None):
        for n, line in enumerate(s.splitlines()):
            if q.casefold() in line.casefold():
                item = QListWidgetItem(f'{name}:{n + 1}: {line[:300]}')
                item.setData(Qt.ItemDataRole.UserRole, (name, n))
                results.addItem(item)
                if results.count() >= 5000:
                    break
    if disk:
        p = QFileDialog.getExistingDirectory(self, 'Search folder', self.directory())
        if not p:
            return
        for root, dirs, files in os.walk(p):
            dirs[:] = [d for d in dirs if d not in ('.git', '.venv', 'node_modules')]
            for f in files:
                path = Path(root) / f
                try:
                    if path.is_symlink() or path.stat().st_size > 2000000:
                        continue
                    scan(str(path), path.read_text())
                except (OSError, UnicodeError):
                    pass
                if results.count() >= 5000:
                    break
            if results.count() >= 5000:
                break
    else:
        for t in self.groups:
            for i in range(t.count()):
                e = t.widget(i)
                scan(e.path or f'Untitled [{self.groups.index(t)}:{i}]', e.text())

    def jump(item):
        name, n = item.data(Qt.ItemDataRole.UserRole)
        if name.startswith('Untitled ['):
            g, i = map(int, name[10:-1].split(':'))
            self.active = self.groups[g]
            self.active.setCurrentIndex(i)
        else:
            self.load(name)
        if self.ed():
            self.ed().setCursorPosition(n, 0)
            self.ed().ensureLineVisible(n)
    results.itemDoubleClicked.connect(jump)

def bookmark(self):
    e = self.ed()
    l = e.getCursorPosition()[0]
    e.markerDelete(l, 1) if e.markersAtLine(l) & 2 else e.markerAdd(l, 1)

def jumpmark(self, d):
    e = self.ed()
    l = e.getCursorPosition()[0]
    n = e.markerFindNext(l + 1, 2) if d > 0 else e.markerFindPrevious(l - 1, 2) if l else -1
    if n < 0:
        n = e.markerFindNext(0, 2) if d > 0 else e.markerFindPrevious(e.lines() - 1, 2)
    if n >= 0:
        e.setCursorPosition(n, 0)
        e.ensureLineVisible(n)

def copymarks(self):
    e = self.ed()
    QApplication.clipboard().setText(''.join((e.text(i) for i in range(e.lines()) if e.markersAtLine(i) & 2)))

def replaceopen(self):
    s, ok = QInputDialog.getText(self, 'Replace in open documents', 'Literal search text')
    if not ok or not s:
        return
    r, ok = QInputDialog.getText(self, 'Replace', 'Replacement')
    if not ok:
        return
    es = [t.widget(i) for t in self.groups for i in range(t.count()) if not t.widget(i).isReadOnly()]
    n = sum((e.text().count(s) for e in es))
    if QMessageBox.question(self, 'Confirm', f'Replace {n} occurrences in open buffers? Files will not be saved automatically.') != QMessageBox.StandardButton.Yes:
        return
    for e in es:
        if s in e.text():
            e.beginUndoAction()
            e.selectAll()
            e.replaceSelectedText(e.text().replace(s, r))
            e.endUndoAction()

def regex_test(self):
    d = QDialog(self)
    d.setWindowTitle('Regex tester')
    d.resize(650, 450)
    l = QVBoxLayout(d)
    p = QLineEdit()
    p.setPlaceholderText('Python regular expression')
    s = QPlainTextEdit(self.ed().selectedText())
    out = QPlainTextEdit()
    out.setReadOnly(True)
    l.addWidget(p)
    l.addWidget(s)
    l.addWidget(out)
    b = QPushButton('Test')
    l.addWidget(b)

    def run():
        try:
            out.setPlainText('\n'.join((f'{m.start()}–{m.end()}: {m.group()!r}' for m in re.finditer(p.text(), s.toPlainText()))))
        except Exception as ex:
            logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
            out.setPlainText(str(ex))
    b.clicked.connect(run)
    d.exec()

def diskreplace(self):
    root = QFileDialog.getExistingDirectory(self, 'Replace in folder')
    if not root:
        return
    a, ok = QInputDialog.getText(self, 'Replace', 'Literal text to find')
    if not ok or not a:
        return
    b, ok = QInputDialog.getText(self, 'Replace', 'Replacement')
    if not ok:
        return
    opened = {str(Path(e.path).resolve()) for t in self.groups for i in range(t.count()) for e in [t.widget(i)] if e.path}

    def scan(stop):
        hits = []
        for directory, dirs, files in os.walk(root, followlinks=False):
            for name in files:
                if stop.is_set():
                    return None
                p = Path(directory) / name
                try:
                    if not stat.S_ISREG(p.lstat().st_mode) or str(p.resolve()) in opened:
                        continue
                    raw = p.read_bytes()
                    s = raw.decode('utf-8')
                    n = s.count(a)
                    if n and '\x00' not in s:
                        hits.append((p, hashlib.sha256(raw).digest(), n))
                except (OSError, UnicodeError):
                    continue
        return hits
    hits = self.task('Preview replacement', scan)
    if not hits:
        return
    if not self.preview('Replace in files', [f'{n} matches: {p}' for p, h, n in hits]):
        return

    def apply(stop):
        done = 0
        errors = []
        for p, h, n in hits:
            if stop.is_set():
                break
            try:
                if p.is_symlink():
                    raise ValueError('Symlink')
                raw = p.read_bytes()
                if hashlib.sha256(raw).digest() != h:
                    raise ValueError('Changed since preview')
                self.backup(p)
                atomic(p, raw.decode().replace(a, b))
                done += 1
            except Exception as ex:
                logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
                errors.append(f'{p}: {ex}')
        return f'Updated {done} files.\n' + '\n'.join(errors)
    r = self.task('Applying replacements', apply)
    if r:
        self.new(r)
