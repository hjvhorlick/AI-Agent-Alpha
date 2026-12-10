import os
import sys
import shutil
import json
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFileDialog, QCheckBox, QProgressBar,
    QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QIcon


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath(os.path.dirname(__file__)))
    return os.path.join(base_path, relative_path)


class InstallWorker(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(bool, str)

    def __init__(self, install_dir: str, api_key: str, create_shortcut: bool):
        super().__init__()
        self.install_dir = install_dir
        self.api_key = api_key.strip()
        self.create_shortcut = create_shortcut

    def run(self):
        try:
            self.progress.emit(10, "Preparing installation folder...")
            os.makedirs(self.install_dir, exist_ok=True)

            source_dir = resource_path("AgentAlpha")
            if not os.path.exists(source_dir):
                # Fallback if running directly from repo
                source_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dist", "AgentAlpha"))

            if not os.path.exists(source_dir):
                self.finished.emit(False, f"Application files not found at:\n{source_dir}")
                return

            self.progress.emit(25, "Copying application files...")
            shutil.copytree(source_dir, self.install_dir, dirs_exist_ok=True)

            if self.api_key:
                self.progress.emit(75, "Saving API configuration...")
                config_dir = os.path.join(self.install_dir, "config")
                os.makedirs(config_dir, exist_ok=True)
                keys_path = os.path.join(config_dir, "api_keys.json")
                data = {}
                if os.path.exists(keys_path):
                    try:
                        with open(keys_path, "r", encoding="utf-8") as f:
                            data = json.load(f)
                    except Exception:
                        data = {}
                data["gemini_api_key"] = self.api_key
                with open(keys_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)

            if self.create_shortcut and sys.platform == "win32":
                self.progress.emit(90, "Creating Desktop shortcut...")
                exe_path = os.path.join(self.install_dir, "AgentAlpha.exe")
                if os.path.exists(exe_path):
                    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
                    shortcut_path = os.path.join(desktop, "AI Agent Alpha.lnk")
                    ps_cmd = (
                        f'$ws = New-Object -ComObject WScript.Shell; '
                        f'$s = $ws.CreateShortcut("{shortcut_path}"); '
                        f'$s.TargetPath = "{exe_path}"; '
                        f'$s.WorkingDirectory = "{self.install_dir}"; '
                        f'$s.Save()'
                    )
                    subprocess.run(
                        ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_cmd],
                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                        check=False,
                    )

            self.progress.emit(100, "Installation complete!")
            self.finished.emit(True, "AI Agent Alpha has been installed successfully.")
        except Exception as e:
            self.finished.emit(False, str(e))


class SinglePageInstaller(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Agent Alpha — Setup")
        self.setFixedSize(520, 380)

        icon_path = resource_path("assets/Agent_Lite_Logo.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.setStyleSheet("""
            QMainWindow { background-color: #0d1117; color: #e6edf3; }
            QLabel { color: #e6edf3; }
            QLineEdit {
                background-color: #161b22; color: #e6edf3;
                border: 1px solid #30363d; border-radius: 6px; padding: 8px;
            }
            QPushButton {
                background-color: #21262d; color: #e6edf3;
                border: 1px solid #30363d; border-radius: 6px; padding: 8px 14px;
            }
            QPushButton:hover { background-color: #30363d; }
            QPushButton:pressed { background-color: #484f58; padding-top: 9px; padding-bottom: 7px; }
            QPushButton#PrimaryBtn {
                background-color: #1f6feb; border: none; font-weight: bold;
            }
            QPushButton#PrimaryBtn:hover { background-color: #388bfd; }
            QPushButton#PrimaryBtn:pressed { background-color: #1158c7; padding-top: 9px; padding-bottom: 7px; }
            QPushButton#PrimaryBtn:disabled { background-color: #21262d; color: #8b949e; }
            QCheckBox { color: #e6edf3; }
            QProgressBar {
                background-color: #161b22; border: 1px solid #30363d;
                border-radius: 6px; text-align: center; color: #e6edf3;
            }
            QProgressBar::chunk { background-color: #1f6feb; border-radius: 5px; }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel("AI Agent Alpha Setup")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        subtitle = QLabel("Install AI Agent Alpha on your computer. Personalization settings can be configured anytime inside the app.")
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #8b949e;")
        layout.addWidget(subtitle)

        # Install location
        layout.addWidget(QLabel("Install Location:"))
        dir_row = QHBoxLayout()
        default_dir = os.path.join(
            os.environ.get("LOCALAPPDATA", os.path.expanduser("~")),
            "AI Agent Alpha"
        )
        self.dir_input = QLineEdit(default_dir)
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.browse_folder)
        dir_row.addWidget(self.dir_input)
        dir_row.addWidget(browse_btn)
        layout.addLayout(dir_row)

        # Optional API Key
        layout.addWidget(QLabel("Gemini API Key (Optional — can be added later in Settings):"))
        api_row = QHBoxLayout()
        self.api_input = QLineEdit()
        self.api_input.setPlaceholderText("Paste your Gemini API key here (AIza...)")
        paste_btn = QPushButton("Paste")
        paste_btn.clicked.connect(lambda: self.api_input.setText(QApplication.clipboard().text().strip()))
        api_row.addWidget(self.api_input)
        api_row.addWidget(paste_btn)
        layout.addLayout(api_row)

        # Options
        self.shortcut_cb = QCheckBox("Create Desktop shortcut")
        self.shortcut_cb.setChecked(True)
        layout.addWidget(self.shortcut_cb)

        self.launch_cb = QCheckBox("Launch AI Agent Alpha after installation")
        self.launch_cb.setChecked(True)
        layout.addWidget(self.launch_cb)

        # Progress
        self.status_label = QLabel("Ready to install.")
        self.status_label.setStyleSheet("color: #8b949e;")
        layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        # Install button
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self.install_btn = QPushButton("Install")
        self.install_btn.setObjectName("PrimaryBtn")
        self.install_btn.setFixedWidth(120)
        self.install_btn.clicked.connect(self.start_install)
        btn_row.addWidget(self.install_btn)
        layout.addLayout(btn_row)

        self.worker = None

    def browse_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Install Folder", self.dir_input.text())
        if folder:
            self.dir_input.setText(os.path.join(folder, "AI Agent Alpha"))

    def start_install(self):
        install_dir = self.dir_input.text().strip()
        if not install_dir:
            QMessageBox.warning(self, "Invalid Path", "Please choose an install location.")
            return

        self.install_btn.setEnabled(False)
        self.worker = InstallWorker(install_dir, self.api_input.text(), self.shortcut_cb.isChecked())
        self.worker.progress.connect(self.on_progress)
        self.worker.finished.connect(self.on_finished)
        self.worker.start()

    def on_progress(self, val: int, msg: str):
        self.progress_bar.setValue(val)
        self.status_label.setText(msg)

    def on_finished(self, ok: bool, msg: str):
        if ok:
            if self.launch_cb.isChecked():
                exe_path = os.path.join(self.dir_input.text().strip(), "AgentAlpha.exe")
                if os.path.exists(exe_path):
                    subprocess.Popen([exe_path], cwd=self.dir_input.text().strip())
            QMessageBox.information(self, "Setup Complete", msg)
            self.close()
        else:
            self.install_btn.setEnabled(True)
            QMessageBox.critical(self, "Installation Failed", msg)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = SinglePageInstaller()
    win.show()
    sys.exit(app.exec())
