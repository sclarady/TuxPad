"""TuxPad editor operations."""
from common import *
from PyQt6.QtCore import pyqtSignal, QEvent

class _Tabs(QTabWidget):
    """Tab widget with a "+" button just after the last tab; double-click on empty tab-strip space opens a new tab."""
    newRequested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.plus = QToolButton(self)
        self.plus.setObjectName('newTabButton')
        self.plus.setText('+')
        self.plus.setToolTip('New tab (Ctrl+N)')
        self.plus.setAutoRaise(True)
        f = self.plus.font()
        f.setPointSize(f.pointSize() + 4)
        f.setBold(True)
        self.plus.setFont(f)
        self.plus.setCursor(Qt.CursorShape.PointingHandCursor)
        self.plus.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.plus.clicked.connect(self.newRequested.emit)
        self.tabBar().installEventFilter(self)

    def place_plus(self):
        bar = self.tabBar()
        self.plus.adjustSize()
        right = bar.geometry().right() + 4 if self.count() else 4
        x = max(0, min(right, self.width() - self.plus.width() - 2))
        y = bar.geometry().top() + max(0, (bar.height() - self.plus.height()) // 2)
        self.plus.move(x, y)
        self.plus.raise_()

    def eventFilter(self, obj, ev):
        if obj is self.tabBar() and ev.type() in (QEvent.Type.Resize, QEvent.Type.Move, QEvent.Type.Show, QEvent.Type.LayoutRequest):
            QTimer.singleShot(0, self.place_plus)
        return super().eventFilter(obj, ev)

    def tabInserted(self, index):
        super().tabInserted(index)
        QTimer.singleShot(0, self.place_plus)

    def tabRemoved(self, index):
        super().tabRemoved(index)
        QTimer.singleShot(0, self.place_plus)

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self.place_plus()

    def showEvent(self, ev):
        super().showEvent(ev)
        QTimer.singleShot(0, self.place_plus)

    def mouseDoubleClickEvent(self, ev):
        pos = ev.position().toPoint()
        strip_bottom = self.tabBar().geometry().bottom()
        if pos.y() <= strip_bottom and not self.tabBar().geometry().contains(pos):
            self.newRequested.emit()
            ev.accept()
        else:
            super().mouseDoubleClickEvent(ev)

def group(self):
    t = _Tabs()
    t.setTabsClosable(True)
    t.setMovable(True)
    self.split.addWidget(t)
    self.groups.append(t)
    t.tabCloseRequested.connect(lambda i: self.closetab(t, i))
    t.currentChanged.connect(lambda i: self.focus(t))
    t.newRequested.connect(lambda: (self.focus(t), self.new(group=t)))
    return t

def ed(self):
    return self.active.currentWidget()

def focus(self, t):
    self.active = t
    self.status()

def status(self):
    e = self.ed()
    if e:
        l, c = e.getCursorPosition()
        self.statusBar().showMessage(f"Line {l + 1}  Column {c + 1}   |   {e.lines()} lines   |   {e.encoding}   |   {e.path or 'Unsaved'}")

def setlexer(self, e, name):
    cls = getattr(Qsci, 'QsciLexer' + str(name), None)
    lex = cls(e) if cls else None
    e.setLexer(lex)
    e.lex = lex
    self.painteditor(e)

def movesplit(self):
    e = self.ed()
    if not e:
        return
    old = self.active
    other = next((t for t in self.groups if t != old), None)
    other = other if other is not None else self.group()
    old.removeTab(old.indexOf(e))
    other.addTab(e, '')
    other.setCurrentWidget(e)
    self.active = other
    e.setFocus()
    self.label(other, e)
    try:
        e.selectionChanged.disconnect()
        e.cursorPositionChanged.disconnect()
        e.modificationChanged.disconnect()
    except TypeError:
        pass
    e.selectionChanged.connect(lambda: self.focus(other))
    e.cursorPositionChanged.connect(lambda *_: self.focus(other))
    e.modificationChanged.connect(lambda *_: self.label(other, e))

def choosefont(self):
    font, ok = QFontDialog.getFont(self.font, self)
    if ok:
        self.font = font
        self.applytheme()

def wrap(self):
    e = self.ed()
    if e:
        e.setWrapMode(Qsci.QsciScintilla.WrapMode.WrapNone if e.wrapMode() != Qsci.QsciScintilla.WrapMode.WrapNone else Qsci.QsciScintilla.WrapMode.WrapWord)

def formatjson(self):
    e = self.ed()
    if not e:
        return
    try:
        s = json.dumps(json.loads(e.text()), indent=4, ensure_ascii=False)
        e.beginUndoAction()
        e.selectAll()
        e.replaceSelectedText(s + '\n')
        e.endUndoAction()
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Invalid JSON', str(ex))

def compare(self):
    p, _ = QFileDialog.getOpenFileNames(self, 'Choose two text files')
    if len(p) != 2:
        return
    try:
        self.new(''.join(difflib.unified_diff(Path(p[0]).read_text().splitlines(True), Path(p[1]).read_text().splitlines(True), fromfile=p[0], tofile=p[1])), modified=True)
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Compare failed', str(ex))

def eol(self, n):
    e = self.ed()
    if e:
        e.convertEols(Qsci.QsciScintilla.EolMode(n))
        e.setEolMode(Qsci.QsciScintilla.EolMode(n))

def syntax(self):
    if not self.ed():
        return
    n, ok = QInputDialog.getItem(self, 'Syntax', 'Language', ['Plain text'] + sorted(set(LEX.values())), 0, False)
    if ok:
        self.setlexer(self.ed(), n)

def encoding(self):
    if not self.ed():
        return
    n, ok = QInputDialog.getItem(self, 'Encoding', 'Save encoding', ['utf-8', 'utf-8-sig', 'utf-16', 'utf-16-le', 'utf-16-be', 'utf-32', 'ascii', 'latin-1'] + [f'cp{i}' for i in range(1250, 1259)], 0, False)
    if ok:
        self.ed().encoding = n
        self.ed().setModified(True)
        self.status()

def dragEnterEvent(self, e):
    if e.mimeData().hasUrls():
        e.acceptProposedAction()

def dropEvent(self, e):
    for u in e.mimeData().urls():
        if u.isLocalFile():
            self.load(u.toLocalFile())

def extra_menus(self):
    menus = {a.text().replace('&', ''): a.menu() for a in self.menuBar().actions()}
    for name in ('Encoding', 'Language', 'Settings', 'Linux', 'Utilities'):
        menus[name] = self.menuBar().addMenu(name)

    def add(menu, label, fn, key=None):
        a = menus[menu].addAction(label)
        a.triggered.connect(lambda checked=False: fn())
        if key:
            a.setShortcut(QKeySequence(key))

    def lines(fn):

        def transform(s):
            ending = '\r\n' if '\r\n' in s else '\r' if '\r' in s and '\n' not in s else '\n'
            return ending.join(fn(s.splitlines())) + (ending if s.endswith(('\r', '\n')) else '')
        return lambda: self.transform(transform)
    for label, fn in [('Uppercase', str.upper), ('Lowercase', str.lower), ('Title case', str.title), ('Invert case', str.swapcase), ('Sentence case', str.capitalize), ('Tabs to spaces', lambda s: s.expandtabs(4)), ('Spaces to tabs', lambda s: re.sub('(?m)^ +', lambda m: '\t' * (len(m[0]) // 4) + ' ' * (len(m[0]) % 4), s))]:
        add('Edit', label, lambda fn=fn: self.transform(fn))
    for label, fn in [('Sort ascending', sorted), ('Sort descending', lambda x: sorted(x, reverse=True)), ('Reverse lines', lambda x: x[::-1]), ('Remove duplicate lines', lambda x: list(dict.fromkeys(x))), ('Remove empty lines', lambda x: [v for v in x if v]), ('Remove blank lines', lambda x: [v for v in x if v.strip()]), ('Trim trailing whitespace', lambda x: [v.rstrip() for v in x]), ('Trim leading whitespace', lambda x: [v.lstrip() for v in x]), ('Join lines', lambda x: [' '.join(x)])]:
        add('Edit', label, lines(fn))
    add('Edit', 'Insert date and time', lambda: self.ed().insert(datetime.datetime.now().isoformat(sep=' ', timespec='seconds')))
    add('Search', 'Find in open documents', lambda: self.search_many(False))
    add('Search', 'Find in files', lambda: self.search_many(True), 'Ctrl+Shift+F')
    add('View', 'Show whitespace', lambda: self.ed().setWhitespaceVisibility(Qsci.QsciScintilla.WhitespaceVisibility.WsInvisible if self.ed().whitespaceVisibility() != Qsci.QsciScintilla.WhitespaceVisibility.WsInvisible else Qsci.QsciScintilla.WhitespaceVisibility.WsVisible))
    add('View', 'Show line endings', lambda: self.ed().setEolVisibility(not self.ed().eolVisibility()))
    add('View', 'Full screen', lambda: self.showNormal() if self.isFullScreen() else self.showFullScreen(), 'F11')
    add('View', 'Fold / unfold all', lambda: self.ed().foldAll())
    add('View', 'Read only', lambda: self.ed().setReadOnly(not self.ed().isReadOnly()))
    add('View', 'Document summary', self.summary)
    add('Encoding', 'Save encoding', self.encoding)
    add('Encoding', 'Unix LF', lambda: self.eol(2))
    add('Encoding', 'Windows CRLF', lambda: self.eol(0))
    add('Encoding', 'Mac CR', lambda: self.eol(1))
    add('Language', 'Select language', self.syntax)
    add('Settings', 'Font', self.choosefont)
    add('Settings', 'Toggle dark theme', self.theme)
    add('Linux', 'Open containing folder', self.folder)
    add('Linux', 'Folder workspace', self.workspace)
    add('Linux', 'Command console', self.console)
    add('Linux', 'Git status', lambda: self.git(['status', '--short', '--branch']))
    add('Linux', 'Git diff', lambda: self.git(['diff', '--']))
    add('Linux', 'Git log', lambda: self.git(['log', '-20', '--oneline']))
    add('Linux', 'Create desktop shortcut', self.desktop)
    add('Utilities', 'File version history', self.history)
    add('Utilities', 'File checksum', self.checksum)
    add('Utilities', 'Password generator', self.password)
    add('Utilities', 'Format XML', lambda: self.transform(lambda s: xml.dom.minidom.parseString(s).toprettyxml(indent='  ')))
    add('Utilities', 'Base64 encode', lambda: self.transform(lambda s: base64.b64encode(s.encode()).decode()))
    add('Utilities', 'Base64 decode', lambda: self.transform(lambda s: base64.b64decode(s, validate=True).decode()))
    add('Utilities', 'URL encode', lambda: self.transform(lambda s: urllib.parse.quote(s, safe='')))
    add('Utilities', 'URL decode', lambda: self.transform(urllib.parse.unquote))
    add('Utilities', 'Hex file viewer', self.hexview)

def transform(self, fn):
    e = self.ed()
    if not e or e.isReadOnly():
        return
    try:
        selected = e.hasSelectedText()
        result = fn(e.selectedText() if selected else e.text())
        e.beginUndoAction()
        try:
            if not selected:
                e.selectAll()
            e.replaceSelectedText(result)
        finally:
            e.endUndoAction()
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Operation failed', str(ex))

def summary(self):
    e = self.ed()
    s = e.text()
    QMessageBox.information(self, 'Document summary', f'Characters: {len(s)}\nWords: {len(s.split())}\nLines: {e.lines()}\nUTF-8 bytes: {len(s.encode())}')

def directory(self):
    e = self.ed()
    return str(Path(e.path).parent) if e and e.path else str(Path.home())

def folder(self):
    QDesktopServices.openUrl(QUrl.fromLocalFile(self.directory()))

def dock(self, title, widget, area=Qt.DockWidgetArea.BottomDockWidgetArea):
    d = QDockWidget(title, self)
    d.setWidget(widget)
    self.addDockWidget(area, d)
    d.show()
    return d

def workspace(self):
    p = QFileDialog.getExistingDirectory(self, 'Workspace', self.directory())
    if not p:
        return
    tree = QTreeView()
    model = QFileSystemModel(tree)
    model.setRootPath(p)
    tree.setModel(model)
    tree.setRootIndex(model.index(p))
    tree.doubleClicked.connect(lambda i: self.load(model.filePath(i)) if model.isDir(i) == False else None)
    self.dock('Workspace', tree, Qt.DockWidgetArea.LeftDockWidgetArea)

def desktop(self):
    try:
        folder = subprocess.check_output(['xdg-user-dir', 'DESKTOP'], text=True).strip()
        p = Path(folder) / 'TuxPad.desktop'
        shutil.copyfile('/usr/share/applications/tuxpad.desktop', p)
        p.chmod(493)
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Desktop shortcut', str(ex))

def rectangle(self):
    e = self.ed()
    e.SendScintilla(2422, 1 if e.SendScintilla(2423) != 1 else 0)

def multiple(self):
    e = self.ed()
    e.SendScintilla(2563, 1)
    e.SendScintilla(2565, 1)
    e.SendScintilla(2567, 1)
    self.statusBar().showMessage('Multiple selections enabled: Ctrl+click to add carets')

def columninsert(self):
    e = self.ed()
    l, c = e.getCursorPosition()
    n, ok = QInputDialog.getInt(self, 'Column insert', 'Number of lines', 1, 1, e.lines() - l)
    if not ok:
        return
    s, ok = QInputDialog.getText(self, 'Column insert', 'Text to insert')
    if ok and (not e.isReadOnly()):
        e.beginUndoAction()
        try:
            for i in range(l + n - 1, l - 1, -1):
                width = len(e.text(i).rstrip('\r\n'))
                e.insertAt(' ' * max(0, c - width) + s, i, min(c, width))
        finally:
            e.endUndoAction()

def sidecompare(self):
    p, _ = QFileDialog.getOpenFileNames(self, 'Choose exactly two text files')
    if len(p) != 2:
        return
    try:
        a, b = [Path(x).read_text() for x in p]
    except Exception as ex:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        QMessageBox.warning(self, 'Compare', str(ex))
        return
    split = QSplitter()
    left = QPlainTextEdit()
    right = QPlainTextEdit()
    left.setReadOnly(True)
    right.setReadOnly(True)
    split.addWidget(left)
    split.addWidget(right)
    aa = a.splitlines()
    bb = b.splitlines()
    la = []
    lb = []
    for tag, i, j, k, l in difflib.SequenceMatcher(None, aa, bb, autojunk=False).get_opcodes():
        for x in range(max(j - i, l - k)):
            la.append(('  ' if tag == 'equal' else '- ') + aa[i + x] if i + x < j else '')
            lb.append(('  ' if tag == 'equal' else '+ ') + bb[k + x] if k + x < l else '')
    left.setPlainText('\n'.join(la))
    right.setPlainText('\n'.join(lb))
    left.verticalScrollBar().valueChanged.connect(right.verticalScrollBar().setValue)
    right.verticalScrollBar().valueChanged.connect(left.verticalScrollBar().setValue)
    self.dock('Comparison: ' + Path(p[0]).name + ' / ' + Path(p[1]).name, split)

def functions(self):
    e = self.ed()
    w = QListWidget()
    for i, s in enumerate(e.text().splitlines()):
        if re.match('^\\s*(?:(?:async\\s+)?def|class|function|fn|func)\\s+\\w+', s):
            item = QListWidgetItem(f'{i + 1}: {s.strip()}')
            item.setData(Qt.ItemDataRole.UserRole, i)
            w.addItem(item)
    w.itemActivated.connect(lambda item: (e.setCursorPosition(item.data(Qt.ItemDataRole.UserRole), 0), e.setFocus()))
    self.dock('Function list (current snapshot)', w, Qt.DockWidgetArea.RightDockWidgetArea)

def actionsmap(self):
    return {m.text().replace('&', '') + '/' + a.text().replace('&', ''): a for m in self.menuBar().actions() if m.menu() for a in m.menu().actions() if a.text()}

def _navigation_applyprefs(self):
    for k, v in self.settings.get('shortcuts', {}).items():
        if k in self.actionsmap():
            self.actionsmap()[k].setShortcut(QKeySequence(v))
    for t in self.groups:
        for i in range(t.count()):
            self.applycolors(t.widget(i))

def persist(self):
    atomic(self.prefs, json.dumps(self.settings))

def shortcuts(self):
    actions = self.actionsmap()
    k, ok = QInputDialog.getItem(self, 'Shortcut mapper', 'Action', list(actions), 0, False)
    if not ok:
        return
    s, ok = QInputDialog.getText(self, 'Shortcut', 'Key sequence (blank clears)', text=actions[k].shortcut().toString())
    if ok:
        q = QKeySequence(s)
        if s and (q.isEmpty() or any((a.shortcut() == q for n, a in actions.items() if n != k))):
            QMessageBox.warning(self, 'Shortcut', 'Invalid or already assigned')
            return
        self.settings.setdefault('shortcuts', {})[k] = s
        self.applyprefs()
        self.persist()

def exportprefs(self):
    p, _ = QFileDialog.getSaveFileName(self, 'Export preferences', 'tuxpad-preferences.json')
    if p:
        atomic(p, json.dumps(self.settings, indent=2))

def importprefs(self):
    p, _ = QFileDialog.getOpenFileName(self, 'Import preferences')
    if p:
        try:
            d = json.loads(Path(p).read_text())
            assert isinstance(d, dict) and isinstance(d.get('shortcuts', {}), dict)
            assert all((isinstance(v, str) for v in d.get('shortcuts', {}).values()))
            assert all((isinstance(d.get(k, ''), str) for k in ['foreground', 'background']))
            self.settings = d
            self.applyprefs()
            self.persist()
        except Exception as ex:
            logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
            QMessageBox.warning(self, 'Preferences', str(ex))
