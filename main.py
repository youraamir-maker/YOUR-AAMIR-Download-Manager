
# YOUR NOVA - Main Application
# Powered by YOUR AAMIR

import sys
import os
import json
import uuid
import socket
import shutil
import subprocess
from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QComboBox, QTableWidget,
    QTableWidgetItem, QProgressBar, QHeaderView, QFileDialog,
    QMessageBox, QStackedWidget, QSpinBox, QCheckBox, QTimeEdit,
    QTextEdit, QDialog, QFormLayout, QStatusBar, QAbstractItemView
)

from PyQt5.QtCore import (
    Qt, QTimer, QTime, QPropertyAnimation, QEasingCurve,
    QPoint, QProcess
)

from PyQt5.QtGui import (
    QIcon, QPixmap, QPainter, QColor, QLinearGradient, QPolygon
)

from styles import DARK_THEME, LIGHT_THEME
from downloader import DownloadWorker, format_bytes


APP_NAME = "YOUR NOVA"
BRAND_FOOTER = "YOUR NOVA  |  POWERED BY YOUR AAMIR"

DATA_DIR = os.path.join(os.path.expanduser("~"), ".your_nova")
HISTORY_FILE = os.path.join(DATA_DIR, "downloads_history.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")


def create_brand_icon(size=64):
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0.0, QColor("#10182A"))
    grad.setColorAt(1.0, QColor("#203957"))

    painter.setBrush(grad)
    painter.setPen(QColor("#FFD166"))
    painter.drawRoundedRect(2, 2, size - 4, size - 4, 14, 14)

    painter.setBrush(QColor("#39D5FF"))
    painter.setPen(Qt.NoPen)

    arrow = QPolygon([
        QPoint(int(size * 0.38), int(size * 0.20)),
        QPoint(int(size * 0.62), int(size * 0.20)),
        QPoint(int(size * 0.62), int(size * 0.49)),
        QPoint(int(size * 0.78), int(size * 0.49)),
        QPoint(int(size * 0.50), int(size * 0.77)),
        QPoint(int(size * 0.22), int(size * 0.49)),
        QPoint(int(size * 0.38), int(size * 0.49)),
    ])

    painter.drawPolygon(arrow)
    painter.setBrush(QColor("#FFD166"))
    painter.drawRoundedRect(
        int(size * 0.22), int(size * 0.81),
        int(size * 0.56), int(size * 0.08), 3, 3
    )

    painter.end()
    return QIcon(pixmap)


class BatchDownloadDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("YOUR NOVA - Batch Downloads")
        self.resize(520, 340)

        layout = QVBoxLayout(self)

        info = QLabel("Paste multiple permitted URLs (one link per line):")
        layout.addWidget(info)

        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText(
            "https://example.com/file1.zip\n"
            "https://example.com/video2"
        )
        layout.addWidget(self.text_edit)

        form = QFormLayout()

        self.quality_combo = QComboBox()
        self.quality_combo.addItems([
            "Direct File",
            "Best Available (MP4)",
            "1080p Full HD",
            "720p HD",
            "480p SD",
            "Audio - MP3",
            "Audio - M4A"
        ])

        form.addRow("Quality:", self.quality_combo)
        layout.addLayout(form)

        buttons = QHBoxLayout()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("ControlBtn")
        cancel_btn.clicked.connect(self.reject)

        add_btn = QPushButton("Add All to Queue")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self.accept)

        buttons.addStretch()
        buttons.addWidget(cancel_btn)
        buttons.addWidget(add_btn)

        layout.addLayout(buttons)

    def get_urls(self):
        lines = self.text_edit.toPlainText().splitlines()

        return [
            url.strip()
            for url in lines
            if url.strip().startswith(("http://", "https://"))
        ]


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        os.makedirs(DATA_DIR, exist_ok=True)

        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(create_brand_icon(64))
        self.resize(1250, 760)
        self.setMinimumSize(950, 600)
        self.setAcceptDrops(True)

        self.settings = self.load_settings()
        self.downloads = self.load_history()

        self.workers = {}
        self.current_filter = "All"
        self.last_clipboard = ""

        self.converter_process = None

        self.init_ui()
        self.apply_theme(self.settings.get("dark_mode", True))
        self.refresh_table()

        self.sys_timer = QTimer(self)
        self.sys_timer.timeout.connect(self.update_system_status)
        self.sys_timer.start(3000)

        self.clip_timer = QTimer(self)
        self.clip_timer.timeout.connect(self.check_clipboard)
        self.clip_timer.start(1500)

        self.queue_timer = QTimer(self)
        self.queue_timer.timeout.connect(self.process_queue_and_schedule)
        self.queue_timer.start(1000)

        self.update_system_status()
        self.animate_startup()

    # -------------------------------------------------
    # STARTUP
    # -------------------------------------------------

    def animate_startup(self):
        self.setWindowOpacity(0.0)

        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(450)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()

    def load_settings(self):
        default_dir = os.path.join(
            os.path.expanduser("~"), "Downloads", "YOUR NOVA"
        )

        defaults = {
            "download_dir": default_dir,
            "max_concurrent": 3,
            "speed_limit_kbps": 0,
            "clipboard_monitor": True,
            "dark_mode": True,
            "schedule_enabled": False,
            "schedule_time": "02:00",
            "max_retries": 3
        }

        if os.path.exists(SETTINGS_FILE):
            try:
                with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
                    defaults.update(json.load(file))
            except Exception:
                pass

        os.makedirs(defaults["download_dir"], exist_ok=True)
        return defaults

    def save_settings(self):
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(self.settings, file, indent=2)

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as file:
                    items = json.load(file)

                for item in items:
                    if item.get("status") in (
                        "Downloading", "Queued", "Finalizing..."
                    ):
                        item["status"] = "Paused"

                return items

            except Exception:
                return []

        return []

    def save_history(self):
        with open(HISTORY_FILE, "w", encoding="utf-8") as file:
            json.dump(self.downloads, file, indent=2)

    # -------------------------------------------------
    # MAIN INTERFACE
    # -------------------------------------------------

    def init_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # SIDEBAR

        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(245)

        side = QVBoxLayout(sidebar)
        side.setContentsMargins(15, 20, 15, 15)
        side.setSpacing(7)

        logo_row = QHBoxLayout()

        logo = QLabel()
        logo.setPixmap(create_brand_icon(48).pixmap(48, 48))

        brand_box = QVBoxLayout()

        brand_title = QLabel("YOUR NOVA")
        brand_title.setObjectName("BrandTitle")

        brand_sub = QLabel("SMART DOWNLOAD STUDIO")
        brand_sub.setObjectName("BrandSubtitle")

        brand_box.addWidget(brand_title)
        brand_box.addWidget(brand_sub)

        logo_row.addWidget(logo)
        logo_row.addLayout(brand_box)

        side.addLayout(logo_row)
        side.addSpacing(15)

        # Animated download icon on the side

        self.emoji_icons = ["⬇️", "📥", "🔽", "📥"]
        self.emoji_index = 0

        self.animated_icon = QLabel("⬇️")
        self.animated_icon.setAlignment(Qt.AlignCenter)
        self.animated_icon.setStyleSheet(
            "font-size: 43px; padding: 12px;"
        )

        side.addWidget(self.animated_icon)

        self.icon_timer = QTimer(self)
        self.icon_timer.timeout.connect(self.animate_download_icon)
        self.icon_timer.start(650)

        side.addSpacing(10)

        self.nav_buttons = {}

        nav_items = [
            ("All", "📁  All Downloads"),
            ("Active", "⬇️  Active Downloads"),
            ("Completed", "✅  Completed"),
            ("Failed", "⚠️  Failed"),
            ("Video", "🎬  Video Downloads"),
            ("Audio", "🎵  Audio Downloads"),
            ("Converter", "🎞️  MP4 Converter"),
            ("Settings", "⚙️  Settings"),
            ("Help", "ℹ️  Help & About")
        ]

        for key, label in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)

            btn.clicked.connect(
                lambda checked, k=key: self.switch_section(k)
            )

            side.addWidget(btn)
            self.nav_buttons[key] = btn

        self.nav_buttons["All"].setChecked(True)

        side.addStretch()

        self.theme_btn = QPushButton("Switch to Light Mode")
        self.theme_btn.setObjectName("GoldBtn")
        self.theme_btn.clicked.connect(self.toggle_theme)

        side.addWidget(self.theme_btn)

        footer = QLabel("POWERED BY YOUR AAMIR")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet(
            "color: #8191AA; font-size: 10px; font-weight: bold;"
        )

        side.addWidget(footer)

        root.addWidget(side)

        # WORKSPACE

        workspace = QWidget()
        work = QVBoxLayout(workspace)

        work.setContentsMargins(16, 16, 16, 12)
        work.setSpacing(12)

        # TOP BAR

        top = QWidget()
        top.setObjectName("TopBar")

        top_layout = QVBoxLayout(top)
        top_layout.setContentsMargins(14, 14, 14, 14)
        top_layout.setSpacing(10)

        input_row = QHBoxLayout()

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText(
            "Paste a permitted video, audio or direct file URL..."
        )

        input_row.addWidget(self.url_input, 4)

        self.quality_combo = QComboBox()
        self.quality_combo.addItems([
            "Direct File",
            "4K Ultra HD (2160p)",
            "2K Quad HD (1440p)",
            "1080p Full HD",
            "720p HD",
            "480p SD",
            "360p",
            "Best Available (MP4)",
            "Audio - MP3",
            "Audio - WAV",
            "Audio - M4A"
        ])

        input_row.addWidget(self.quality_combo, 2)

        download_btn = QPushButton("⬇ Download Now")
        download_btn.setObjectName("PrimaryBtn")
        download_btn.clicked.connect(
            lambda: self.add_download_from_input(True)
        )

        input_row.addWidget(download_btn)

        queue_btn = QPushButton("Add to Queue")
        queue_btn.setObjectName("ControlBtn")
        queue_btn.clicked.connect(
            lambda: self.add_download_from_input(False)
        )

        input_row.addWidget(queue_btn)

        batch_btn = QPushButton("Batch URLs")
        batch_btn.setObjectName("GoldBtn")
        batch_btn.clicked.connect(self.open_batch_dialog)

        input_row.addWidget(batch_btn)

        top_layout.addLayout(input_row)

        control_row = QHBoxLayout()

        self.folder_label = QLabel(
            "Save to: " + self.settings["download_dir"]
        )

        control_row.addWidget(self.folder_label)

        browse_btn = QPushButton("Change Folder")
        browse_btn.setObjectName("ControlBtn")
        browse_btn.clicked.connect(self.choose_download_folder)

        control_row.addWidget(browse_btn)
        control_row.addStretch()

        start_btn = QPushButton("Start / Resume")
        start_btn.setObjectName("ControlBtn")
        start_btn.clicked.connect(self.start_selected)

        pause_btn = QPushButton("Pause")
        pause_btn.setObjectName("ControlBtn")
        pause_btn.clicked.connect(self.pause_selected)

        retry_btn = QPushButton("Retry Failed")
        retry_btn.setObjectName("ControlBtn")
        retry_btn.clicked.connect(self.retry_selected)

        cancel_btn = QPushButton("Cancel / Remove")
        cancel_btn.setObjectName("DangerBtn")
        cancel_btn.clicked.connect(self.cancel_selected)

        control_row.addWidget(start_btn)
        control_row.addWidget(pause_btn)
        control_row.addWidget(retry_btn)
        control_row.addWidget(cancel_btn)

        top_layout.addLayout(control_row)

        work.addWidget(top)

        # PAGE STACK

        self.stack = QStackedWidget()

        self.table = QTableWidget(0, 7)

        self.table.setHorizontalHeaderLabels([
            "File Name",
            "Format / Quality",
            "Size",
            "Progress",
            "Speed",
            "ETA",
            "Status"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.Stretch
        )

        for col in range(1, 7):
            self.table.horizontalHeader().setSectionResizeMode(
                col, QHeaderView.ResizeToContents
            )

        self.table.setColumnWidth(3, 150)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

        self.stack.addWidget(self.table)

        self.settings_page = self.build_settings_page()
        self.converter_page = self.build_converter_page()
        self.help_page = self.build_help_page()

        self.stack.addWidget(self.settings_page)
        self.stack.addWidget(self.converter_page)
        self.stack.addWidget(self.help_page)

        work.addWidget(self.stack)

        root.addWidget(workspace)

        # STATUS BAR

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.conn_label = QLabel("Connection: Checking...")
        self.disk_label = QLabel("Free Space: Checking...")

        self.brand_status = QLabel(BRAND_FOOTER)
        self.brand_status.setStyleSheet(
            "color: #FFD166; font-weight: bold;"
        )

        self.status_bar.addWidget(self.conn_label)
        self.status_bar.addWidget(QLabel("  |  "))
        self.status_bar.addWidget(self.disk_label)
        self.status_bar.addPermanentWidget(self.brand_status)

    def animate_download_icon(self):
        self.emoji_index = (
            self.emoji_index + 1
        ) % len(self.emoji_icons)

        self.animated_icon.setText(
            self.emoji_icons[self.emoji_index]
        )

    # -------------------------------------------------
    # SETTINGS PAGE
    # -------------------------------------------------

    def build_settings_page(self):

        page = QWidget()
        page.setObjectName("Card")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        title = QLabel("YOUR NOVA - Settings")
        title.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #39D5FF;"
        )

        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(12)

        self.concurrent_spin = QSpinBox()
        self.concurrent_spin.setRange(1, 8)
        self.concurrent_spin.setValue(
            self.settings["max_concurrent"]
        )

        form.addRow(
            "Maximum Simultaneous Downloads:",
            self.concurrent_spin
        )

        self.speed_spin = QSpinBox()
        self.speed_spin.setRange(0, 100000)
        self.speed_spin.setSuffix(" KB/s (0 = Unlimited)")
        self.speed_spin.setValue(
            self.settings["speed_limit_kbps"]
        )

        form.addRow("Speed Limit:", self.speed_spin)

        self.retry_spin = QSpinBox()
        self.retry_spin.setRange(0, 10)
        self.retry_spin.setValue(
            self.settings["max_retries"]
        )

        form.addRow("Automatic Retry Attempts:", self.retry_spin)

        self.clip_check = QCheckBox(
            "Detect copied URLs from Clipboard"
        )

        self.clip_check.setChecked(
            self.settings["clipboard_monitor"]
        )

        form.addRow("Clipboard Monitor:", self.clip_check)

        self.sched_check = QCheckBox(
            "Enable Scheduled Queue Start"
        )

        self.sched_check.setChecked(
            self.settings["schedule_enabled"]
        )

        self.sched_time = QTimeEdit()

        hh, mm = map(
            int, self.settings["schedule_time"].split(":")
        )

        self.sched_time.setTime(QTime(hh, mm))

        schedule_row = QHBoxLayout()
        schedule_row.addWidget(self.sched_check)
        schedule_row.addWidget(self.sched_time)

        form.addRow("Scheduler:", schedule_row)

        layout.addLayout(form)

        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("PrimaryBtn")
        save_btn.clicked.connect(self.apply_and_save_settings)

        layout.addWidget(save_btn)
        layout.addStretch()

        return page

    # -------------------------------------------------
    # MP4 CONVERTER
    # -------------------------------------------------

    def build_converter_page(self):

        page = QWidget()
        page.setObjectName("Card")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(15)

        title = QLabel("🎞️ YOUR NOVA - Video Converter")
        title.setStyleSheet(
            "font-size: 21px; font-weight: bold; color: #39D5FF;"
        )

        layout.addWidget(title)

        description = QLabel(
            "Convert video files already saved on your computer into MP4."
        )

        description.setWordWrap(True)
        layout.addWidget(description)

        form = QFormLayout()

        self.converter_input = QLineEdit()
        self.converter_input.setReadOnly(True)
        self.converter_input.setPlaceholderText(
            "Select a video from your computer..."
        )

        input_row = QHBoxLayout()
        input_row.addWidget(self.converter_input)

        select_btn = QPushButton("Browse Video")
        select_btn.setObjectName("ControlBtn")
        select_btn.clicked.connect(self.select_converter_input)

        input_row.addWidget(select_btn)

        form.addRow("Input Video:", input_row)

        self.converter_output = QLineEdit()
        self.converter_output.setReadOnly(True)
        self.converter_output.setPlaceholderText(
            "Choose where to save the MP4 file..."
        )

        output_row = QHBoxLayout()
        output_row.addWidget(self.converter_output)

        output_btn = QPushButton("Save As")
        output_btn.setObjectName("ControlBtn")
        output_btn.clicked.connect(self.select_converter_output)

        output_row.addWidget(output_btn)

        form.addRow("Output File:", output_row)

        layout.addLayout(form)

        self.converter_status = QLabel(
            "Status: Waiting for a video"
        )

        layout.addWidget(self.converter_status)

        self.converter_progress = QProgressBar()
        self.converter_progress.setRange(0, 0)
        self.converter_progress.hide()

        layout.addWidget(self.converter_progress)

        self.convert_btn = QPushButton("Convert to MP4")
        self.convert_btn.setObjectName("PrimaryBtn")
        self.convert_btn.clicked.connect(self.start_conversion)

        layout.addWidget(self.convert_btn)

        note = QLabel(
            "Note: FFmpeg must be installed and available on your computer. "
            "Conversion changes the video format; it cannot restore detail "
            "that was not present in the original video."
        )

        note.setWordWrap(True)
        note.setStyleSheet("color: #94A3B8;")
        layout.addWidget(note)

        layout.addStretch()

        return page

    def select_converter_input(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Video",
            "",
            "Video Files (*.mp4 *.mkv *.avi *.mov *.webm *.flv *.wmv);;All Files (*)"
        )

        if path:
            self.converter_input.setText(path)

            base = os.path.splitext(path)[0]
            self.converter_output.setText(base + "_converted.mp4")

    def select_converter_output(self):

        path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Converted MP4",
            self.converter_output.text(),
            "MP4 Video (*.mp4)"
        )

        if path:
            if not path.lower().endswith(".mp4"):
                path += ".mp4"

            self.converter_output.setText(path)

    def start_conversion(self):

        source = self.converter_input.text().strip()
        output = self.converter_output.text().strip()

        if not source or not os.path.isfile(source):
            QMessageBox.warning(
                self, "Missing Video",
                "Please select a video file first."
            )
            return

        if not output:
            QMessageBox.warning(
                self, "Missing Output",
                "Please select an output location."
            )
            return

        if os.path.abspath(source) == os.path.abspath(output):
            QMessageBox.warning(
                self, "Invalid Output",
                "Input and output files must be different."
            )
            return

        ffmpeg = shutil.which("ffmpeg")

        if not ffmpeg:
            QMessageBox.warning(
                self,
                "FFmpeg Not Found",
                "FFmpeg is not installed or is not available in PATH. "
                "Install FFmpeg before using the converter."
            )
            return

        self.converter_process = QProcess(self)

        self.converter_process.finished.connect(
            self.on_conversion_finished
        )

        self.converter_process.errorOccurred.connect(
            self.on_conversion_error
        )

        self.converter_status.setText("Status: Converting...")
        self.converter_progress.show()
        self.convert_btn.setEnabled(False)

        arguments = [
            "-y",
            "-i", source,
            "-c:v", "libx264",
            "-c:a", "aac",
            "-movflags", "+faststart",
            output
        ]

        self.converter_process.start(ffmpeg, arguments)

    def on_conversion_finished(self, exit_code, exit_status):

        self.converter_progress.hide()
        self.convert_btn.setEnabled(True)

        if exit_code == 0 and exit_status == QProcess.NormalExit:
            self.converter_status.setText(
                "Status: Conversion completed!"
            )

            QMessageBox.information(
                self,
                "YOUR NOVA",
                "MP4 conversion completed successfully."
            )

        else:
            self.converter_status.setText(
                "Status: Conversion failed."
            )

            QMessageBox.warning(
                self,
                "Conversion Failed",
                "FFmpeg could not convert this video. "
                "Check whether the source file is supported."
            )

    def on_conversion_error(self, error):

        self.converter_progress.hide()
        self.convert_btn.setEnabled(True)

        self.converter_status.setText(
            "Status: Converter error."
        )

    # -------------------------------------------------
    # HELP PAGE
    # -------------------------------------------------

    def build_help_page(self):

        page = QWidget()
        page.setObjectName("Card")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("YOUR NOVA - Help & About")
        title.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #FFD166;"
        )

        layout.addWidget(title)

        info = QLabel(
            "YOUR NOVA - Smart Download Studio\n\n"
            "Features:\n"
            "• Direct HTTP/HTTPS downloads\n"
            "• Supported video and audio downloads\n"
            "• Quality selection where supported\n"
            "• Multiple downloads and queue\n"
            "• Pause, resume, retry and cancel\n"
            "• Download history\n"
            "• Clipboard URL detection\n"
            "• Scheduled queue\n"
            "• Local video to MP4 conversion with FFmpeg\n\n"
            "Important:\n"
            "Website compatibility depends on the website and downloader.\n"
            "Downloads must be authorized. This application does not bypass "
            "DRM, paywalls or access restrictions."
        )

        info.setWordWrap(True)
        layout.addWidget(info)
        layout.addStretch()

        return page

    # -------------------------------------------------
    # NAVIGATION AND THEME
    # -------------------------------------------------

    def switch_section(self, key):

        for name, button in self.nav_buttons.items():
            button.setChecked(name == key)

        if key == "Settings":
            self.stack.setCurrentIndex(1)

        elif key == "Converter":
            self.stack.setCurrentIndex(2)

        elif key == "Help":
            self.stack.setCurrentIndex(3)

        else:
            self.current_filter = key
            self.stack.setCurrentIndex(0)
            self.refresh_table()

    def apply_theme(self, dark_mode):

        self.setStyleSheet(
            DARK_THEME if dark_mode else LIGHT_THEME
        )

        self.theme_btn.setText(
            "Switch to Light Mode"
            if dark_mode else "Switch to Dark Mode"
        )

    def toggle_theme(self):

        new_mode = not self.settings.get("dark_mode", True)

        self.settings["dark_mode"] = new_mode

        self.save_settings()
        self.apply_theme(new_mode)

    # -------------------------------------------------
    # SETTINGS ACTIONS
    # -------------------------------------------------

    def apply_and_save_settings(self):

        self.settings["max_concurrent"] = self.concurrent_spin.value()
        self.settings["speed_limit_kbps"] = self.speed_spin.value()
        self.settings["max_retries"] = self.retry_spin.value()

        self.settings["clipboard_monitor"] = (
            self.clip_check.isChecked()
        )

        self.settings["schedule_enabled"] = (
            self.sched_check.isChecked()
        )

        self.settings["schedule_time"] = (
            self.sched_time.time().toString("HH:mm")
        )

        self.save_settings()

        for worker in self.workers.values():
            worker.set_speed_limit(
                self.settings["speed_limit_kbps"]
            )

        QMessageBox.information(
            self,
            "YOUR NOVA",
            "Settings saved successfully."
        )

    def choose_download_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Download Folder",
            self.settings["download_dir"]
        )

        if folder:
            self.settings["download_dir"] = folder
            self.save_settings()

            self.folder_label.setText("Save to: " + folder)

    # -------------------------------------------------
    # DRAG AND DROP / CLIPBOARD
    # -------------------------------------------------

    def dragEnterEvent(self, event):

        if event.mimeData().hasUrls() or event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event):

        if event.mimeData().hasUrls():

            urls = [
                url.toString()
                for url in event.mimeData().urls()
            ]

            if urls:
                self.url_input.setText(urls[0])

        elif event.mimeData().hasText():

            self.url_input.setText(
                event.mimeData().text().strip()
            )

    def check_clipboard(self):

        if not self.settings.get("clipboard_monitor", True):
            return

        text = QApplication.clipboard().text().strip()

        if (
            text != self.last_clipboard
            and text.startswith(("http://", "https://"))
        ):

            self.last_clipboard = text

            if not self.url_input.text().strip():
                self.url_input.setText(text)

                self.status_bar.showMessage(
                    "URL detected from clipboard!",
                    3000
                )

    # -------------------------------------------------
    # DOWNLOAD MANAGEMENT
    # -------------------------------------------------

    def open_batch_dialog(self):

        dialog = BatchDownloadDialog(self)

        if dialog.exec_() == QDialog.Accepted:

            urls = dialog.get_urls()
            quality = dialog.quality_combo.currentText()

            for url in urls:
                self.enqueue_task(
                    url, quality, start_now=False
                )

    def add_download_from_input(self, start_now=True):

        url = self.url_input.text().strip()

        if not url.startswith(("http://", "https://")):

            QMessageBox.warning(
                self,
                "Invalid URL",
                "Please enter a valid HTTP or HTTPS URL."
            )

            return

        quality = self.quality_combo.currentText()

        self.url_input.clear()

        self.enqueue_task(
            url, quality, start_now=start_now
        )

    def enqueue_task(self, url, quality, start_now=True):

        category = (
            "Audio" if quality.startswith("Audio")
            else ("Video" if quality != "Direct File" else "File")
        )

        initial_name = (
            os.path.basename(url.split("?")[0])
            or "Fetching metadata..."
        )

        task = {
            "id": str(uuid.uuid4()),
            "url": url,
            "filename": initial_name,
            "quality": quality,
            "category": category,
            "folder": self.settings["download_dir"],
            "size": "Unknown",
            "progress": 0.0,
            "speed": "0 KB/s",
            "eta": "--:--",
            "status": "Queued",
            "added_at": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        self.downloads.insert(0, task)

        self.save_history()
        self.refresh_table()

        if start_now:
            self.start_worker(task)

    def start_worker(self, task):

        tid = task["id"]

        if tid in self.workers:
            old_worker = self.workers[tid]

            if old_worker.isRunning():
                old_worker.resume()
                task["status"] = "Downloading"
                self.refresh_table()
                return

        task["status"] = "Downloading"

        worker = DownloadWorker(
            task,
            speed_limit_kbps=self.settings["speed_limit_kbps"],
            max_retries=self.settings["max_retries"]
        )

        worker.progress_signal.connect(
            self.on_worker_progress
        )

        worker.finished_signal.connect(
            self.on_worker_finished
        )

        self.workers[tid] = worker
        worker.start()

        self.refresh_table()

    def on_worker_progress(
        self, tid, pct, speed, eta, size_str, status, filename
    ):

        for task in self.downloads:

            if task["id"] == tid:

                task["progress"] = pct
                task["speed"] = speed
                task["eta"] = eta

                if size_str and size_str != "Unknown":
                    task["size"] = size_str

                task["status"] = status

                if filename:
                    task["filename"] = filename

                break

        self.refresh_table()

    def on_worker_finished(self, tid, success, message):

        for task in self.downloads:

            if task["id"] == tid:

                if success:

                    task["progress"] = 100.0
                    task["status"] = "Completed"
                    task["speed"] = "0 KB/s"
                    task["eta"] = "00m 00s"

                else:

                    if message == "Paused":
                        task["status"] = "Paused"

                    elif "Cancelled" in message:
                        task["status"] = "Cancelled"

                    else:
                        task["status"] = "Failed (" + str(message) + ")"

                break

        self.save_history()
        self.refresh_table()

    def process_queue_and_schedule(self):

        schedule_enabled = self.settings.get(
            "schedule_enabled", False
        )

        if schedule_enabled:

            now = datetime.now().strftime("%H:%M")
            scheduled = self.settings.get("schedule_time")

            if now != scheduled:
                return

        active_count = sum(
            1 for worker in self.workers.values()
            if worker.isRunning()
        )

        maximum = self.settings.get("max_concurrent", 3)

        if active_count >= maximum:
            return

        for task in reversed(self.downloads):

            if task["status"] == "Queued":

                self.start_worker(task)
                break

    # -------------------------------------------------
    # SELECTED DOWNLOAD CONTROLS
    # -------------------------------------------------

    def get_selected_task_ids(self):

        ids = []

        for index in self.table.selectionModel().selectedRows():

            item = self.table.item(index.row(), 0)

            if item:
                ids.append(item.data(Qt.UserRole))

        return ids

    def start_selected(self):

        for tid in self.get_selected_task_ids():

            for task in self.downloads:

                if (
                    task["id"] == tid
                    and task["status"] != "Completed"
                ):

                    self.start_worker(task)

    def pause_selected(self):

        for tid in self.get_selected_task_ids():

            if tid in self.workers:

                worker = self.workers[tid]

                if worker.isRunning():
                    worker.pause()

            for task in self.downloads:

                if (
                    task["id"] == tid
                    and task["status"] in ("Downloading", "Queued")
                ):

                    task["status"] = "Paused"

        self.save_history()
        self.refresh_table()

    def retry_selected(self):

        for tid in self.get_selected_task_ids():

            for task in self.downloads:

                if (
                    task["id"] == tid
                    and (
                        "Failed" in task["status"]
                        or task["status"] == "Cancelled"
                    )
                ):

                    task["progress"] = 0.0
                    task["status"] = "Queued"

        self.save_history()
        self.refresh_table()

    def cancel_selected(self):

        selected = set(self.get_selected_task_ids())

        for tid in selected:

            if tid in self.workers:

                worker = self.workers[tid]

                if worker.isRunning():
                    worker.cancel()

        self.downloads = [
            task for task in self.downloads
            if task["id"] not in selected
        ]

        self.save_history()
        self.refresh_table()

    # -------------------------------------------------
    # DOWNLOAD TABLE
    # -------------------------------------------------

    def refresh_table(self):

        filtered = []

        for task in self.downloads:

            status = task["status"]
            category = task["category"]

            if self.current_filter == "All":
                filtered.append(task)

            elif self.current_filter == "Active":
                if status in (
                    "Downloading", "Queued",
                    "Finalizing...", "Paused"
                ):
                    filtered.append(task)

            elif self.current_filter == "Completed":
                if status == "Completed":
                    filtered.append(task)

            elif self.current_filter == "Failed":
                if "Failed" in status or status == "Cancelled":
                    filtered.append(task)

            elif self.current_filter == "Video":
                if category == "Video":
                    filtered.append(task)

            elif self.current_filter == "Audio":
                if category == "Audio":
                    filtered.append(task)

        self.table.setRowCount(len(filtered))

        for row, task in enumerate(filtered):

            name_item = QTableWidgetItem(
                task.get("filename", "Unknown")
            )

            name_item.setData(Qt.UserRole, task["id"])

            self.table.setItem(row, 0, name_item)

            self.table.setItem(
                row, 1,
                QTableWidgetItem(task.get("quality", ""))
            )

            self.table.setItem(
                row, 2,
                QTableWidgetItem(task.get("size", "Unknown"))
            )

            progress = QProgressBar()
            progress.setValue(
                int(task.get("progress", 0))
            )

            progress.setFormat(
                f"{task.get('progress', 0):.1f}%"
            )

            self.table.setCellWidget(row, 3, progress)

            self.table.setItem(
                row, 4,
                QTableWidgetItem(task.get("speed", "0 KB/s"))
            )

            self.table.setItem(
                row, 5,
                QTableWidgetItem(task.get("eta", "--:--"))
            )

            self.table.setItem(
                row, 6,
                QTableWidgetItem(task.get("status", "Queued"))
            )

    # -------------------------------------------------
    # SYSTEM STATUS
    # -------------------------------------------------

    def update_system_status(self):

        try:

            total, used, free = shutil.disk_usage(
                self.settings["download_dir"]
            )

            self.disk_label.setText(
                "Storage Free: "
                + format_bytes(free)
                + " / "
                + format_bytes(total)
            )

        except Exception:

            self.disk_label.setText("Storage Free: N/A")

        try:

            connection = socket.create_connection(
                ("1.1.1.1", 53),
                timeout=1.5
            )

            connection.close()

            self.conn_label.setText("Connection: Online")
            self.conn_label.setStyleSheet(
                "color: #39D5FF; font-weight: bold;"
            )

        except OSError:

            self.conn_label.setText("Connection: Offline")
            self.conn_label.setStyleSheet(
                "color: #EF4444; font-weight: bold;"
            )

    # -------------------------------------------------
    # CLOSE APPLICATION
    # -------------------------------------------------

    def closeEvent(self, event):

        for worker in self.workers.values():

            if worker.isRunning():
                worker.cancel()

        if (
            self.converter_process is not None
            and self.converter_process.state() != QProcess.NotRunning
        ):
            self.converter_process.kill()

        self.save_history()
        self.save_settings()

        event.accept()


if __name__ == "__main__":

    QApplication.setAttribute(
        Qt.AA_EnableHighDpiScaling, True
    )

    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec_())
