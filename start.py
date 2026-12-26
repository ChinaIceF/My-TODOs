import os
import sys
from pathlib import Path

import PyQt5
from PyQt5.QtCore import QCoreApplication, QLockFile, Qt
from PyQt5.QtNetwork import QLocalServer, QLocalSocket

from PyQt5.QtWidgets import QApplication
from ui import TODOApplication, data_dir

import siui

siui.core.globals.SiGlobal.siui.colors["SVG_COLOR_A"] = "#E8E2EE"


# Some Windows installations resolve Qt's plugin directory relative to the project.
plugins = Path(PyQt5.__file__).parent / "Qt5" / "plugins"
if plugins.is_dir():
    QCoreApplication.addLibraryPath(plugins.as_posix())
    if sys.platform == "win32":
        os.environ["QT_PLUGIN_PATH"] = str(plugins)
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(plugins / "platforms")


def listen_for_launches(app):
    # Coordinate only processes using the same task file.
    import uuid
    name = "My-TODOs-" + uuid.uuid5(uuid.NAMESPACE_URL, os.path.normcase(str(data_dir))).hex
    lock = QLockFile(str(data_dir / ".my-todos.lock"))
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        client = QLocalSocket()
        client.connectToServer(name)
        if client.waitForConnected(1000):
            client.disconnectFromServer()
            sys.exit(0)
        if not lock.tryLock(1000):
            from PyQt5.QtWidgets import QMessageBox
            QMessageBox.warning(None, "My-TODOs", "无法打开任务目录，请检查写入权限或稍后重试。")
            sys.exit(1)
    server = QLocalServer(app)
    server.setSocketOptions(QLocalServer.UserAccessOption)
    if sys.platform != "win32":
        QLocalServer.removeServer(name)
    if not server.listen(name):
        raise RuntimeError(server.errorString())
    return lock, server


if __name__ == "__main__":
    app = QApplication(sys.argv)
    if "--check" not in sys.argv:
        lock, server = listen_for_launches(app)
    window = TODOApplication()
    if "--check" in sys.argv:
        window.setAttribute(Qt.WA_DontShowOnScreen)
        window.show()
        window.header_panel.overview_button.setChecked(True)
        app.processEvents()
        sys.exit(0)
    def restore_existing_window():
        while server.hasPendingConnections():
            server.nextPendingConnection().deleteLater()
        window.restoreWindow()

    server.newConnection.connect(restore_existing_window)
    window.tray.show()
    window.show()
    code = app.exec_()
    server.close()
    lock.unlock()
    sys.exit(code)
