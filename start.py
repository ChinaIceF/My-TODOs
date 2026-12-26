import os
import sys
from pathlib import Path

import PyQt5
from PyQt5.QtCore import QCoreApplication, Qt

from PyQt5.QtWidgets import QApplication
from ui import TODOApplication

import siui

siui.core.globals.SiGlobal.siui.colors["SVG_COLOR_A"] = "#E8E2EE"


# Some Windows installations resolve Qt's plugin directory relative to the project.
plugins = Path(PyQt5.__file__).parent / "Qt5" / "plugins"
if plugins.is_dir():
    QCoreApplication.addLibraryPath(plugins.as_posix())
    if sys.platform == "win32":
        os.environ["QT_PLUGIN_PATH"] = str(plugins)
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(plugins / "platforms")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TODOApplication()
    if "--check" in sys.argv:
        window.setAttribute(Qt.WA_DontShowOnScreen)
        window.show()
        window.header_panel.overview_button.setChecked(True)
        app.processEvents()
        sys.exit(0)
    window.tray.show()
    window.show()
    sys.exit(app.exec_())
