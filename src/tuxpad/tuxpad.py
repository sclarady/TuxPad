from common import *
from window import MainWindow
if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setApplicationName('TuxPad')
    app.setDesktopFileName('tuxpad')
    app.setWindowIcon(QIcon('/usr/share/icons/hicolor/128x128/apps/tuxpad.png'))
    w = MainWindow()
    w.show()
    for p in sys.argv[1:]:
        w.load(p)
    sys.exit(app.exec())
