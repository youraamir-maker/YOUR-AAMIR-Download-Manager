# main.py
# YOUR AAMIR Download Manager - Main Application
# POWERED BY YOUR AAMIR

import sys
import os
import json
import uuid
import socket
import shutil
from datetime import datetime

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QProgressBar, QHeaderView, QFileDialog, QMessageBox, QStackedWidget,
    QSpinBox, QCheckBox, QTimeEdit, QTextEdit, QDialog, QFormLayout,
    QStatusBar, QAbstractItemView
)
from PyQt5.QtCore import Qt, QTimer, QTime, QPropertyAnimation, QEasingCurve, QPoint
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QColor, QLinearGradient, QPolygon

from styles import DARK_THEME, LIGHT_THEME
from downloader import DownloadWorker, format_bytes


APP_NAME = "YOUR AAMIR Download Manager"
BRAND_FOOTER = "YOUR AAMIR  |  POWERED BY YOUR AAMIR"
DATA_DIR = os.path.join(os.path.expanduser("~"), ".your_aamir_dm")
HISTORY_FILE = os.path.join(DATA_DIR, "downloads_history.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")


def create_brand_icon(size=64):
    """Generates a custom vector logo in Black, Electric Blue, and Gold."""
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)

    grad = QLinearGradient(0, 0, size, size)
    grad.setColorAt(0.0, QColor("#0B0E14"))
    grad.setColorAt(1.0, QColor("#1E293B"))
    painter.setBrush(grad)
    painter.setPen(QColor("#FFD700"))
    painter.drawRoundedRect(2, 2, size - 4, size - 4, 14, 14)

    painter.setBrush(QColor("#00D2FF"))
    painter.setPen(Qt.NoPen)
    arrow = QPolygon([
        QPoint(int(size * 0.38), int(size * 0.22)),
        QPoint(int(size * 0.62), int(size * 0.22)),
        QPoint(int(size * 0.62), int(size * 0.50)),
        QPoint(int(size * 0.76), int(size * 0.50)),
        QPoint(int(size * 0.50), int(size * 0.76)),
        QPoint(int(size * 0.24), int(size * 0.50)),
        QPoint(int(size * 0.38), int(size * 0.50)),
    ])
    painter.drawPolygon(arrow)

    painter.setBrush(QColor("#FFD700"))
    painter.drawRoundedRect(int(size * 0.22), int(size * 0.80), int(size * 0.56), int(size * 0.08), 3, 3)
    painter.end()
    return QIcon(pixmap)


class BatchDownloadDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Batch URL Download - YOUR AAMIR")
        self.resize(520, 340)
        layout = QVBoxLayout(self)

        info = QLabel("Paste multiple URLs below (one link per line):")
        info.setStyleSheet("font-weight: bold;")
        layout.addWidget(info)

        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("https://example.com/file1.zip\nhttps://example.com/video2")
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
        form.addRow("Default Format / Quality:", self.quality_combo)
        layout.addLayout(form)

        btn_row = QHBoxLayout()
        add_btn = QPushButton("Add All to Queue")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("ControlBtn")
        cancel_btn.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(add_btn)
        layout.addLayout(btn_row)

    def get_urls(self):
        lines = self.text_edit.toPlainText().splitlines()
        return [u.strip() for u in lines if u.strip().startswith(("http://", "https://"))]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        os.makedirs(DATA_DIR, exist_ok=True)
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(create_brand_icon(64))
        self.resize(1180, 720)
        self.setAcceptDrops(True)

        self.settings = self.load_settings()
        self.downloads = self.load_history()
        self.workers = {}
        self.current_filter = "All"
        self.last_clipboard = ""

        self.init_ui()
        self.apply_theme(self.settings.get("dark_mode", True))
        self.refresh_table()

        self.sys_timer = QTimer(self)
        self.sys_timer.timeout.connect(self.update_system_status)
        self.sys_timer.start(2000)

        self.clip_timer = QTimer(self)
        self.clip_timer.timeout.connect(self.check_clipboard)
        self.clip_timer.start(1500)

        self.queue_timer = QTimer(self)
        self.queue_timer.timeout.connect(self.process_queue_and_schedule)
        self.queue_timer.start(1000)

        self.update_system_status()
        self.animate_startup()

    def animate_startup(self):
        self.setWindowOpacity(0.0)
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(350)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()

    def load_settings(self):
        default_dir = os.path.join(os.path.expanduser("~"), "Downloads", "YOUR_AAMIR")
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
                with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                    defaults.update(json.load(f))
            except Exception:
                pass
        os.makedirs(defaults["download_dir"], exist_ok=True)
        return defaults

    def save_settings(self):
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=2)

    def load_history(self):
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                    items = json.load(f)
                    for item in items:
                        if item.get("status") in ("Downloading", "Queued", "Finalizing..."):
                            item["status"] = "Paused"
                    return items
            except Exception:
                return []
        return []

    def save_history(self):
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(self.downloads, f, indent=2)

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QHBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(235)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(14, 20, 14, 16)
        side_layout.setSpacing(6)

        logo_row = QHBoxLayout()
        logo_lbl = QLabel()
        logo_lbl.setPixmap(create_brand_icon(42).pixmap(42, 42))
        title_box = QVBoxLayout()
        title_lbl = QLabel("YOUR AAMIR")
        title_lbl.setObjectName("BrandTitle")
        sub_lbl = QLabel("DOWNLOAD MANAGER")
        sub_lbl.setObjectName("BrandSubtitle")
        title_box.addWidget(title_lbl)
        title_box.addWidget(sub_lbl)
        logo_row.addWidget(logo_lbl)
        logo_row.addLayout(title_box)
        side_layout.addLayout(logo_row)
        side_layout.addSpacing(18)

        self.nav_buttons = {}
        nav_items = [
            ("All", "All Downloads"),
            ("Active", "Active Downloads"),
            ("Completed", "Completed Downloads"),
            ("Failed", "Failed Downloads"),
            ("Video", "Video Downloads"),
            ("Audio", "Audio Downloads"),
            ("Settings", "Settings"),
            ("Help", "Help & About"),
        ]

        for key, label in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("NavButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, k=key: self.switch_section(k))
            side_layout.addWidget(btn)
            self.nav_buttons[key] = btn

        self.nav_buttons["All"].setChecked(True)
        side_layout.addStretch()

        self.theme_btn = QPushButton("Switch to Light Mode")
        self.theme_btn.setObjectName("GoldBtn")
        self.theme_btn.clicked.connect(self.toggle_theme)
        side_layout.addWidget(self.theme_btn)

        brand_tag = QLabel("POWERED BY YOUR AAMIR")
        brand_tag.setAlignment(Qt.AlignCenter)
        brand_tag.setStyleSheet("color: #64748B; font-size: 10px; font-weight: bold; margin-top: 8px;")
        side_layout.addWidget(brand_tag)

        root_layout.addWidget(sidebar)

        workspace = QWidget()
        work_layout = QVBoxLayout(workspace)
        work_layout.setContentsMargins(16, 16, 16, 12)
        work_layout.setSpacing(12)

        top_bar = QWidget()
        top_bar.setObjectName("TopBar")
        top_layout = QVBoxLayout(top_bar)
        top_layout.setContentsMargins(14, 14, 14, 14)
        top_layout.setSpacing(10)

        input_row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Paste or Drag & Drop a legal URL here (Video, Audio, or Direct File)...")
        input_row.addWidget(self.url_input, stretch=4)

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
        input_row.addWidget(self.quality_combo, stretch=2)

        add_btn = QPushButton("+ Download Now")
        add_btn.setObjectName("PrimaryBtn")
        add_btn.clicked.connect(lambda: self.add_download_from_input(start_now=True))
        input_row.addWidget(add_btn)

        queue_btn = QPushButton("Add to Queue")
        queue_btn.setObjectName("ControlBtn")
        queue_btn.clicked.connect(lambda: self.add_download_from_input(start_now=False))
        input_row.addWidget(queue_btn)

        batch_btn = QPushButton("Batch URLs")
        batch_btn.setObjectName("GoldBtn")
        batch_btn.clicked.connect(self.open_batch_dialog)
        input_row.addWidget(batch_btn)

        top_layout.addLayout(input_row)

        ctrl_row = QHBoxLayout()
        self.folder_label = QLabel(f"Save to: {self.settings['download_dir']}")
        self.folder_label.setStyleSheet("font-size: 12px; color: #94A3B8;")
        ctrl_row.addWidget(self.folder_label)

        browse_btn = QPushButton("Change Folder")
        browse_btn.setObjectName("ControlBtn")
        browse_btn.clicked.connect(self.choose_download_folder)
        ctrl_row.addWidget(browse_btn)

        ctrl_row.addStretch()

        start_btn = QPushButton("Start / Resume")
        start_btn.setObjectName("ControlBtn")
        start_btn.clicked.connect(self.start_selected)
        ctrl_row.addWidget(start_btn)

        pause_btn = QPushButton("Pause")
        pause_btn.setObjectName("ControlBtn")
        pause_btn.clicked.connect(self.pause_selected)
        ctrl_row.addWidget(pause_btn)

        retry_btn = QPushButton("Retry Failed")
        retry_btn.setObjectName("ControlBtn")
        retry_btn.clicked.connect(self.retry_selected)
        ctrl_row.addWidget(retry_btn)

        cancel_btn = QPushButton("Cancel / Remove")
        cancel_btn.setObjectName("DangerBtn")
        cancel_btn.clicked.connect(self.cancel_selected)
        ctrl_row.addWidget(cancel_btn)

        top_layout.addLayout(ctrl_row)
        work_layout.addWidget(top_bar)

        self.stack = QStackedWidget()

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "File Name", "Format / Quality", "Size", "Progress", "Speed", "ETA", "Status"
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        for col in range(1, 7):
            self.table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeToContents)
        self.table.setColumnWidth(3, 150)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.stack.addWidget(self.table)

        self.stack.addWidget(self.build_settings_page())
        self.stack.addWidget(self.build_help_page())

        work_layout.addWidget(self.stack)
        root_layout.addWidget(workspace)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.conn_label = QLabel("Connection: Checking...")
        self.disk_label = QLabel("Free Space: Calculating...")
        self.brand_status = QLabel(BRAND_FOOTER)
        self.brand_status.setStyleSheet("color: #FFD700; font-weight: bold;")

        self.status_bar.addWidget(self.conn_label)
        self.status_bar.addWidget(QLabel("  |  "))
        self.status_bar.addWidget(self.disk_label)
        self.status_bar.addPermanentWidget(self.brand_status)

    def build_settings_page(self):
        page = QWidget()
        page.setObjectName("Card")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)

        header = QLabel("Settings & Download Preferences")
        header.setStyleSheet("font-size: 18px; font-weight: bold; color: #00D2FF;")
        layout.addWidget(header)

        form = QFormLayout()
        form.setSpacing(12)

        self.concurrent_spin = QSpinBox()
        self.concurrent_spin.setRange(1, 8)
        self.concurrent_spin.setValue(self.settings["max_concurrent"])
        form.addRow("Max Simultaneous Downloads:", self.concurrent_spin)

        self.speed_spin = QSpinBox()
        self.speed_spin.setRange(0, 100000)
        self.speed_spin.setSuffix(" KB/s (0 = Unlimited)")
        self.speed_spin.setValue(self.settings["speed_limit_kbps"])
        form.addRow("Global Speed Limit per Download:", self.speed_spin)

        self.retry_spin = QSpinBox()
        self.retry_spin.setRange(0, 10)
        self.retry_spin.setValue(self.settings["max_retries"])
        form.addRow("Auto-Retry Attempts on Failure:", self.retry_spin)

        self.clip_check = QCheckBox("Automatically detect copied URLs from Clipboard")
        self.clip_check.setChecked(self.settings["clipboard_monitor"])
        form.addRow("Clipboard Detection:", self.clip_check)

        self.sched_check = QCheckBox("Enable Scheduled Queue Start")
        self.sched_check.setChecked(self.settings["schedule_enabled"])
        self.sched_time = QTimeEdit()
        hh, mm = map(int, self.settings["schedule_time"].split(":"))
        self.sched_time.setTime(QTime(hh, mm))
        sched_row = QHBoxLayout()
        sched_row.addWidget(self.sched_check)
        sched_row.addWidget(self.sched_time)
        form.addRow("Download Scheduler:", sched_row)

        layout.addLayout(form)

        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("PrimaryBtn")
        save_btn.setFixedWidth(180)
        save_btn.clicked.connect(self.apply_and_save_settings)
        layout.addWidget(save_btn)
        layout.addStretch()
        return page

    def build_help_page(self):
        page = QWidget()
        page.setObjectName("Card")
        layout = QVBoxLayout(page)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        title = QLabel("YOUR AAMIR Download Manager — Help & About")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #FFD700;")
        layout.addWidget(title)

        info = QLabel(
            "Version: 1.0.0 (Windows 7 / 8 / 10 / 11 Compatible)\n"
            "Branding: YOUR AAMIR — POWERED BY YOUR AAMIR\n\n"
            "How to Use:\n"
            "1. Paste or drag-and-drop any direct file URL or legally permitted video/audio link into the top bar.\n"
            "2. Choose your preferred format or resolution (4K, 2K, 1080p, 720p, 480p, 360p, MP4, MP3, WAV, M4A).\n"
            "3. Click 'Download Now' for immediate transfer or 'Add to Queue' for batch/scheduled downloading.\n"
            "4. Use the sidebar filters to manage Active, Completed, Failed, Video, or Audio tasks.\n\n"
            "Legal & Open-Source Notice:\n"
            "Built 100% with free and open-source software (Python, PyQt5, yt-dlp, FFmpeg).\n"
            "This tool does not bypass DRM or download copyrighted/restricted content. Use only on sources "
            "where you own the rights or have explicit permission to download."
        )
        info.setWordWrap(True)
        info.setStyleSheet("font-size: 13px; line-height: 1.5;")
        layout.addWidget(info)
        layout.addStretch()
        return page

    def apply_theme(self, dark_mode):
        self.setStyleSheet(DARK_THEME if dark_mode else LIGHT_THEME)
        self.theme_btn.setText("Switch to Light Mode" if dark_mode else "Switch to Dark Mode")

    def toggle_theme(self):
        new_mode = not self.settings.get("dark_mode", True)
        self.settings["dark_mode"] = new_mode
        self.save_settings()
        self.apply_theme(new_mode)

    def apply_and_save_settings(self):
        self.settings["max_concurrent"] = self.concurrent_spin.value()
        self.settings["speed_limit_kbps"] = self.speed_spin.value()
        self.settings["max_retries"] = self.retry_spin.value()
        self.settings["clipboard_monitor"] = self.clip_check.isChecked()
        self.settings["schedule_enabled"] = self.sched_check.isChecked()
        self.settings["schedule_time"] = self.sched_time.time().toString("HH:mm")
        self.save_settings()

        for worker in self.workers.values():
            worker.set_speed_limit(self.settings["speed_limit_kbps"])

        QMessageBox.information(self, "Saved", "Preferences updated successfully!")

    def switch_section(self, key):
        for k, btn in self.nav_buttons.items():
            btn.setChecked(k == key)

        if key == "Settings":
            self.stack.setCurrentIndex(1)
        elif key == "Help":
            self.stack.setCurrentIndex(2)
        else:
            self.current_filter = key
            self.stack.setCurrentIndex(0)
            self.refresh_table()

    def choose_download_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Download Folder", self.settings["download_dir"])
        if folder:
            self.settings["download_dir"] = folder
            self.save_settings()
            self.folder_label.setText(f"Save to: {folder}")

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() or event.mimeData().hasText():
            event.acceptProposedAction()

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            urls = [u.toString() for u in event.mimeData().urls()]
            if urls:
                self.url_input.setText(urls[0])
        elif event.mimeData().hasText():
            self.url_input.setText(event.mimeData().text().strip())

    def check_clipboard(self):
        if not self.settings.get("clipboard_monitor", True):
            return
        text = QApplication.clipboard().text().strip()
        if text != self.last_clipboard and text.startswith(("http://", "https://")):
            self.last_clipboard = text
            if not self.url_input.text().strip():
                self.url_input.setText(text)
                self.status_bar.showMessage("URL detected from clipboard!", 3000)

    def open_batch_dialog(self):
        dlg = BatchDownloadDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            urls = dlg.get_urls()
            quality = dlg.quality_combo.currentText()
            for u in urls:
                self.enqueue_task(u, quality, start_now=False)

    def add_download_from_input(self, start_now=True):
        url = self.url_input.text().strip()
        if not url.startswith(("http://", "https://")):
            QMessageBox.warning(self, "Invalid URL", "Please enter a valid http:// or https:// URL.")
            return
        quality = self.quality_combo.currentText()
        self.url_input.clear()
        self.enqueue_task(url, quality, start_now=start_now)

    def enqueue_task(self, url, quality, start_now=True):
        category = "Audio" if quality.startswith("Audio") else ("Video" if quality != "Direct File" else "File")
        initial_name = os.path.basename(url.split("?")[0]) or "Fetching metadata..."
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
        if tid in self.workers and self.workers[tid].isRunning():
            self.workers[tid].resume()
            task["status"] = "Downloading"
            self.refresh_table()
            return

        task["status"] = "Downloading"
        worker = DownloadWorker(
            task,
            speed_limit_kbps=self.settings["speed_limit_kbps"],
            max_retries=self.settings["max_retries"]
        )
        worker.progress_signal.connect(self.on_worker_progress)
        worker.finished_signal.connect(self.on_worker_finished)
        self.workers[tid] = worker
        worker.start()
        self.refresh_table()

    def on_worker_progress(self, tid, pct, speed, eta, size_str, status, filename):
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
                        task["status"] = f"Failed ({message})"
                break
        self.save_history()
        self.refresh_table()

    def process_queue_and_schedule(self):
        if self.settings.get("schedule_enabled", False):
            now_str = datetime.now().strftime("%H:%M")
            if now_str == self.settings.get("schedule_time"):
                for t in self.downloads:
                    if t["status"] == "Queued":
                        self.start_worker(t)

        active_count = sum(1 for w in self.workers.values() if w.isRunning())
        if active_count < self.settings.get("max_concurrent", 3):
            for t in reversed(self.downloads):
                if t["status"] == "Queued":
                    self.start_worker(t)
                    break

    def get_selected_task_ids(self):
        ids = []
        for idx in self.table.selectionModel().selectedRows():
            item = self.table.item(idx.row(), 0)
            if item:
                ids.append(item.data(Qt.UserRole))
        return ids

    def start_selected(self):
        for tid in self.get_selected_task_ids():
            for t in self.downloads:
                if t["id"] == tid and t["status"] != "Completed":
                    self.start_worker(t)

    def pause_selected(self):
        for tid in self.get_selected_task_ids():
            if tid in self.workers and self.workers[tid].isRunning():
                self.workers[tid].pause()
            for t in self.downloads:
                if t["id"] == tid and t["status"] in ("Downloading", "Queued"):
                    t["status"] = "Paused"
        self.save_history()
        self.refresh_table()

    def retry_selected(self):
        for tid in self.get_selected_task_ids():
            for t in self.downloads:
                if t["id"] == tid and ("Failed" in t["status"] or t["status"] == "Cancelled"):
                    t["progress"] = 0.0
                    self.start_worker(t)

    def cancel_selected(self):
        selected = set(self.get_selected_task_ids())
        for tid in selected:
            if tid in self.workers and self.workers[tid].isRunning():
                self.workers[tid].cancel()
        self.downloads = [t for t in self.downloads if t["id"] not in selected]
        self.save_history()
        self.refresh_table()

    def refresh_table(self):
        filtered = []
        for t in self.downloads:
            st = t["status"]
            cat = t["category"]
            if self.current_filter == "All":
                filtered.append(t)
            elif self.current_filter == "Active" and st in ("Downloading", "Queued", "Finalizing...", "Paused"):
                filtered.append(t)
            elif self.current_filter == "Completed" and st == "Completed":
                filtered.append(t)
            elif self.current_filter == "Failed" and ("Failed" in st or st == "Cancelled"):
                filtered.append(t)
            elif self.current_filter == "Video" and cat == "Video":
                filtered.append(t)
            elif self.current_filter == "Audio" and cat == "Audio":
                filtered.append(t)

        self.table.setRowCount(len(filtered))
        for row, task in enumerate(filtered):
            name_item = QTableWidgetItem(task["filename"])
            name_item.setData(Qt.UserRole, task["id"])
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, QTableWidgetItem(task["quality"]))
            self.table.setItem(row, 2, QTableWidgetItem(task["size"]))

            pbar = QProgressBar()
            pbar.setValue(int(task["progress"]))
            pbar.setFormat(f"{task['progress']:.1f}%")
            self.table.setCellWidget(row, 3, pbar)

            self.table.setItem(row, 4, QTableWidgetItem(task["speed"]))
            self.table.setItem(row, 5, QTableWidgetItem(task["eta"]))
            self.table.setItem(row, 6, QTableWidgetItem(task["status"]))

    def update_system_status(self):
        try:
            total, used, free = shutil.disk_usage(self.settings["download_dir"])
            self.disk_label.setText(f"Storage Free: {format_bytes(free)} / {format_bytes(total)}")
        except Exception:
            self.disk_label.setText("Storage Free: N/A")

        try:
            socket.create_connection(("1.1.1.1", 53), timeout=1.5).close()
            self.conn_label.setText("Connection: Online")
            self.conn_label.setStyleSheet("color: #00D2FF; font-weight: bold;")
        except OSError:
            self.conn_label.setText("Connection: Offline")
            self.conn_label.setStyleSheet("color: #EF4444; font-weight: bold;")

    def closeEvent(self, event):
        for w in self.workers.values():
            if w.isRunning():
                w.cancel()
        self.save_history()
        self.save_settings()
        event.accept()


if __name__ == "__main__":
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
