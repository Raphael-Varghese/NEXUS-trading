import sys
from PySide6.QtWidgets import QApplication
from nexus.ui.main_window import MainWindow
from nexus.ui.styles import DARK_STYLE


def main() -> None:
    app = QApplication(sys.argv)
    app.setApplicationName("NEXUS Trading")
    app.setStyleSheet(DARK_STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
