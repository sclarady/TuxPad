"""TuxPad main window operations."""
from common import *

def _base_initialize(self):
    QMainWindow.__init__(self)
    self.resize(1100, 760)
    self.setWindowTitle(TITLE)
    self.dark = False
    self.font = QFont('Monospace', 11)
    self.split = QSplitter()
    self.setCentralWidget(self.split)
    self.groups = []
    self.active = self.group()
    self.lastfind = ''
    self.recover = True
    menus = {n: self.menuBar().addMenu(n) for n in ['&File', '&Edit', '&Search', '&View', '&Tools']}
    self.bar = self.addToolBar('Main')
    self.bar.setMovable(False)

    def act(menu, label, fn, key=None, toolbar=False):
        a = QAction(label, self)
        a.triggered.connect(fn)
        menus[menu].addAction(a)
        if key:
            a.setShortcut(QKeySequence(key))
        if toolbar:
            self.bar.addAction(a)
    for label, fn, key in [('New', lambda: self.new(), 'Ctrl+N'), ('Open…', self.open, 'Ctrl+O'), ('Save', lambda: self.save(), 'Ctrl+S'), ('Save As…', lambda: self.save(True), 'Ctrl+Shift+S'), ('Save All', self.saveall, 'Ctrl+Alt+S'), ('Close Tab', self.closecurrent, 'Ctrl+W'), ('Exit', self.close, 'Ctrl+Q')]:
        act('&File', label, fn, key, label in ['New', 'Open…', 'Save'])
    for label, method, key in [('Undo', 'undo', 'Ctrl+Z'), ('Redo', 'redo', 'Ctrl+Y'), ('Cut', 'cut', 'Ctrl+X'), ('Copy', 'copy', 'Ctrl+C'), ('Paste', 'paste', 'Ctrl+V'), ('Select All', 'selectAll', 'Ctrl+A'), ('Duplicate Line', 'duplicateLine', 'Ctrl+D')]:
        act('&Edit', label, lambda checked=False, m=method: getattr(self.ed(), m)() if self.ed() else None, key)
    act('&Search', 'Find / Replace…', self.finddialog, 'Ctrl+F', True)
    act('&Search', 'Replace…', self.finddialog, 'Ctrl+H')
    act('&Search', 'Go to Line…', self.goto, 'Ctrl+G')
    act('&Search', 'Find Next', self.nextfind, 'F3')
    act('&View', 'Split / Move Tab', self.movesplit)
    act('&View', 'Toggle Dark Theme', self.theme)
    act('&View', 'Font…', self.choosefont)
    act('&View', 'Zoom In', lambda: self.ed().zoomIn(), 'Ctrl++')
    act('&View', 'Zoom Out', lambda: self.ed().zoomOut(), 'Ctrl+-')
    act('&View', 'Toggle Word Wrap', self.wrap)
    act('&Tools', 'Format JSON', self.formatjson)
    act('&Tools', 'Compare Two Files…', self.compare)
    act('&Tools', 'Convert to LF', lambda: self.eol(2))
    act('&Tools', 'Convert to CRLF', lambda: self.eol(0))
    act('&Tools', 'Change Syntax…', self.syntax)
    act('&Tools', 'Change Save Encoding…', self.encoding)
    self.extra_menus()
    self.restore()
    self.timer = QTimer(self)
    self.timer.timeout.connect(self.snapshot)
    self.timer.start(15000)
    self.setAcceptDrops(True)

def _navigation_initialize(self):
    self.recording = None
    self.macro = []
    self._base_initialize()
    self.setWindowTitle(TITLE)
    self.prefs = ROOT / 'preferences.json'
    try:
        self.settings = json.loads(self.prefs.read_text())
    except Exception:
        logger.error('Handled exception in %s', sys._getframe().f_code.co_name, exc_info=True)
        self.settings = {}
    menus = {a.text().replace('&', ''): a.menu() for a in self.menuBar().actions()}

    def add(m, n, f, k=None):
        a = menus[m].addAction(n)
        a.triggered.connect(lambda checked=False: f())
        if k:
            a.setShortcut(QKeySequence(k))
    for m, n, f, k in [('Search', 'Toggle bookmark', self.bookmark, 'Ctrl+F2'), ('Search', 'Next bookmark', lambda: self.jumpmark(1), 'F2'), ('Search', 'Previous bookmark', lambda: self.jumpmark(-1), 'Shift+F2'), ('Search', 'Clear bookmarks', lambda: self.ed().markerDeleteAll(1), None), ('Search', 'Copy bookmarked lines', self.copymarks, None), ('Search', 'Replace in open documents', self.replaceopen, None), ('Edit', 'Column selection', self.rectangle, None), ('Edit', 'Enable multiple selections', self.multiple, None), ('Edit', 'Column insert', self.columninsert, None), ('Tools', 'Side-by-side comparison', self.sidecompare, None), ('View', 'Function list', self.functions, None), ('Settings', 'Shortcut mapper', self.shortcuts, None), ('Settings', 'Editor colors', self.colors, None), ('Settings', 'Export preferences', self.exportprefs, None), ('Settings', 'Import preferences', self.importprefs, None), ('Utilities', 'Regular expression tester', self.regex_test, None), ('Utilities', 'Duplicate file finder', self.duplicates, None), ('Utilities', 'Verify SHA-256', self.verifyhash, None), ('Utilities', 'Recover readable text', self.recovertext, None), ('Linux', 'Open interactive terminal', self.terminal, None)]:
        add(m, n, f, k)
    self.applyprefs()

def _document_initialize(self):
    self.secure = set()
    self.record = None
    self.playing = False
    self._navigation_initialize()
    self.setWindowTitle(TITLE)
    menus = {a.text().replace('&', ''): a.menu() for a in self.menuBar().actions()}
    menus['Macro'] = self.menuBar().addMenu('Macro')
    for menu, label, fn in [('Macro', 'Start recording', self.startmacro), ('Macro', 'Stop and save', self.stopmacro), ('Macro', 'Play saved macro', self.playmacro), ('Search', 'Replace in files (preview)', self.diskreplace), ('Edit', 'Smart paste', self.smartpaste), ('Settings', 'Syntax colors…', self.styles), ('Utilities', 'Batch rename (preview)', self.batchrename), ('File', 'Secure document mode', self.securemode), ('Linux', 'Run custom script', self.customscript)]:
        menus[menu].addAction(label).triggered.connect(lambda checked=False, f=fn: f())
    self.applyprefs()

def _utilities_initialize(self):
    self._document_initialize()
    self.setWindowTitle(TITLE)
    menus = {a.text().replace('&', ''): a.menu() for a in self.menuBar().actions()}
    menus['Help'] = self.menuBar().addMenu('Help')
    for m, n, f in [('View', 'Document overview', self.overview), ('View', 'Live log monitor', self.logmonitor), ('File', 'Large text file viewer', self.largeview), ('Utilities', 'File metadata', self.metadata), ('Utilities', 'CSV viewer / editor', self.csv_editor), ('Utilities', 'Hex editor', self.hexedit), ('Utilities', 'Detect text encoding', self.detect_encoding), ('Linux', 'Saved command library', self.commands), ('Settings', 'Backup manager', self.backup_manager), ('Help', 'User guide (PDF)', self.userguide), ('Help', 'About TuxPad', self.about)]:
        action = menus[m].addAction(n)
        action.triggered.connect(lambda checked=False, f=f: f())
        if n == 'User guide (PDF)':
            action.setShortcut(QKeySequence('F1'))
    self.applyprefs()
