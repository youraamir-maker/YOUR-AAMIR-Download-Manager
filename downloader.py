
# downloader.py
# YOUR NOVA - Core Multi-Threaded Download Engine
# POWERED BY YOUR NOVA

import os
import re
import time
import urllib.parse
import requests
import yt_dlp

from PyQt5.QtCore import QThread, pyqtSignal


def format_bytes(size):
    if not size or size <= 0:
        return "Unknown"

    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0

    return f"{size:.2f} PB"


def format_time(seconds):
    if seconds is None or seconds < 0:
        return "--:--"

    m, s = divmod(int(seconds), 60)
    h, m = divmod(m, 60)

    if h > 0:
        return f"{h}h {m:02d}m {s:02d}s"

    return f"{m:02d}m {s:02d}s"


def sanitize_filename(name):
    name = str(name or "download")
    name = re.sub(r'[\\/*?:"<>|]', "_", name)
    name = name.strip().rstrip(". ")

    if not name:
        name = "download"

    return name[:180]


class DownloadWorker(QThread):

    progress_signal = pyqtSignal(
        str, float, str, str, str, str, str
    )

    finished_signal = pyqtSignal(str, bool, str)

    def __init__(self, task_data, speed_limit_kbps=0, max_retries=3):
        super().__init__()

        self.task = task_data
        self.speed_limit_kbps = speed_limit_kbps
        self.max_retries = max_retries

        self._is_paused = False
        self._is_cancelled = False

    def pause(self):
        self._is_paused = True

    def resume(self):
        self._is_paused = False

    def cancel(self):
        self._is_cancelled = True
        self._is_paused = False

    def set_speed_limit(self, kbps):
        self.speed_limit_kbps = max(0, kbps)

    def wait_if_paused(self):
        while self._is_paused and not self._is_cancelled:
            time.sleep(0.3)

        if self._is_cancelled:
            raise Exception("Cancelled by user")

    def is_direct_file(self, url):
        direct_exts = (
            ".zip", ".rar", ".7z", ".exe", ".msi", ".iso",
            ".pdf", ".mp4", ".mkv", ".avi", ".mp3",
            ".wav", ".m4a", ".tar", ".gz", ".apk"
        )

        parsed = urllib.parse.urlparse(url)
        return parsed.path.lower().endswith(direct_exts)

    def run(self):
        url = self.task["url"]
        attempt = 0

        while attempt <= self.max_retries:

            if self._is_cancelled:
                self.finished_signal.emit(
                    self.task["id"], False, "Cancelled"
                )
                return

            try:
                self.wait_if_paused()

                if (
                    self.is_direct_file(url)
                    and self.task["quality"] == "Direct File"
                ):
                    self._download_direct_http()
                else:
                    self._download_media_ytdlp()

                return

            except Exception as e:

                if self._is_cancelled:
                    self.finished_signal.emit(
                        self.task["id"], False, "Cancelled"
                    )
                    return

                if self._is_paused:
                    self.finished_signal.emit(
                        self.task["id"], False, "Paused"
                    )
                    return

                attempt += 1

                if attempt <= self.max_retries:

                    self.progress_signal.emit(
                        self.task["id"],
                        0,
                        "0 KB/s",
                        "--:--",
                        self.task.get("size", "Unknown"),
                        f"Retrying ({attempt}/{self.max_retries})...",
                        self.task.get("filename", "Download")
                    )

                    for _ in range(20):
                        self.wait_if_paused()
                        time.sleep(0.1)

                else:
                    self.finished_signal.emit(
                        self.task["id"],
                        False,
                        f"Error: {str(e)[:150]}"
                    )

    def _download_direct_http(self):

        url = self.task["url"]
        folder = self.task["folder"]

        os.makedirs(folder, exist_ok=True)

        filename = self.task.get("filename", "")

        if not filename or filename == "Fetching metadata...":
            parsed_name = os.path.basename(
                urllib.parse.urlparse(url).path
            )

            filename = (
                sanitize_filename(
                    urllib.parse.unquote(parsed_name)
                )
                or f"download_{int(time.time())}.bin"
            )

        filename = sanitize_filename(filename)
        filepath = os.path.join(folder, filename)

        existing_size = (
            os.path.getsize(filepath)
            if os.path.exists(filepath)
            else 0
        )

        headers = {
            "User-Agent": "YOUR-NOVA-Download-Manager/1.0"
        }

        if existing_size > 0:
            headers["Range"] = f"bytes={existing_size}-"

        with requests.get(
            url,
            headers=headers,
            stream=True,
            timeout=(20, 60)
        ) as response:

            if response.status_code == 416:
                self.progress_signal.emit(
                    self.task["id"],
                    100.0,
                    "0 KB/s",
                    "00m 00s",
                    format_bytes(existing_size),
                    "Completed",
                    filename
                )

                self.finished_signal.emit(
                    self.task["id"], True, "Completed"
                )
                return

            response.raise_for_status()

            is_resumed = response.status_code == 206

            if is_resumed:
                mode = "ab"
            else:
                mode = "wb"
                existing_size = 0

            total_size = (
                int(response.headers.get("content-length", 0))
                + existing_size
            )

            downloaded = existing_size

            start_time = time.time()
            last_ui_update = start_time
            bytes_since_last = 0

            with open(filepath, mode) as file:

                for chunk in response.iter_content(
                    chunk_size=32768
                ):

                    self.wait_if_paused()

                    if self._is_cancelled:
                        raise Exception("Download cancelled")

                    if not chunk:
                        continue

                    file.write(chunk)
                    file.flush()

                    chunk_len = len(chunk)
                    downloaded += chunk_len
                    bytes_since_last += chunk_len

                    # Speed limit
                    if self.speed_limit_kbps > 0:

                        expected_time = (
                            chunk_len /
                            (self.speed_limit_kbps * 1024)
                        )

                        time.sleep(expected_time)

                    now = time.time()
                    elapsed = now - last_ui_update

                    if elapsed >= 0.4:

                        speed = bytes_since_last / elapsed

                        pct = (
                            downloaded / total_size * 100.0
                            if total_size > 0
                            else 0.0
                        )

                        eta = (
                            (total_size - downloaded) / speed
                            if total_size > 0 and speed > 0
                            else -1
                        )

                        self.progress_signal.emit(
                            self.task["id"],
                            min(pct, 99.9),
                            f"{format_bytes(speed)}/s",
                            format_time(eta),
                            format_bytes(total_size),
                            "Downloading",
                            filename
                        )

                        last_ui_update = now
                        bytes_since_last = 0

        self.progress_signal.emit(
            self.task["id"],
            100.0,
            "0 KB/s",
            "00m 00s",
            format_bytes(downloaded),
            "Completed",
            filename
        )

        self.finished_signal.emit(
            self.task["id"], True, "Completed"
        )

    def _download_media_ytdlp(self):

        url = self.task["url"]
        folder = self.task["folder"]
        quality = self.task["quality"]
        media_type = self.task["category"]

        os.makedirs(folder, exist_ok=True)

        quality_map = {

            "4K Ultra HD (2160p)":
                "bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/best[height<=2160][ext=mp4]/best",

            "2K Quad HD (1440p)":
                "bestvideo[height<=1440][ext=mp4]+bestaudio[ext=m4a]/best[height<=1440][ext=mp4]/best",

            "1080p Full HD":
                "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best",

            "720p HD":
                "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best",

            "480p SD":
                "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best",

            "360p":
                "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best",

            "Best Available (MP4)":
                "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",

            "Audio - MP3":
                "bestaudio/best",

            "Audio - WAV":
                "bestaudio/best",

            "Audio - M4A":
                "bestaudio[ext=m4a]/bestaudio/best",
        }

        ydl_format = quality_map.get(quality, "best")

        def progress_hook(data):

            self.wait_if_paused()

            if self._is_cancelled:
                raise Exception("Download cancelled by user")

            if data["status"] == "downloading":

                total = (
                    data.get("total_bytes")
                    or data.get("total_bytes_estimate")
                    or 0
                )

                downloaded = data.get("downloaded_bytes", 0)
                speed = data.get("speed") or 0
                eta = data.get("eta")

                pct = (
                    downloaded / total * 100.0
                    if total > 0
                    else 0.0
                )

                fname = os.path.basename(
                    data.get(
                        "filename",
                        self.task.get("filename", "Download")
                    )
                )

                self.progress_signal.emit(
                    self.task["id"],
                    min(pct, 99.9),
                    f"{format_bytes(speed)}/s" if speed else "0 KB/s",
                    format_time(eta),
                    format_bytes(total),
                    "Downloading",
                    fname
                )

            elif data["status"] == "finished":

                fname = os.path.basename(
                    data.get("filename", "Download")
                )

                self.progress_signal.emit(
                    self.task["id"],
                    99.9,
                    "Processing...",
                    "00m 01s",
                    format_bytes(data.get("total_bytes", 0)),
                    "Finalizing...",
                    fname
                )

        ydl_opts = {

            "format": ydl_format,

            # Original title and episode name from available metadata
            "outtmpl": os.path.join(
                folder,
                "%(title)s.%(ext)s"
            ),

            "progress_hooks": [progress_hook],

            "noplaylist": True,
            "continuedl": True,
            "quiet": True,
            "no_warnings": True,
            "geo_bypass": False,
            "windowsfilenames": True,

            "retries": self.max_retries,
            "fragment_retries": self.max_retries,
            "file_access_retries": self.max_retries,
        }

        if self.speed_limit_kbps > 0:
            ydl_opts["ratelimit"] = (
                self.speed_limit_kbps * 1024
            )

        if media_type == "Audio":

            audio_codec = "mp3"

            if "WAV" in quality:
                audio_codec = "wav"

            elif "M4A" in quality:
                audio_codec = "m4a"

            ydl_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_codec,
                "preferredquality": "192",
            }]

        else:
            ydl_opts["merge_output_format"] = "mp4"

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            info = ydl.extract_info(
                url,
                download=True
            )

            title = sanitize_filename(
                info.get("title", "media_download")
            )

            if media_type == "Video":
                ext = "mp4"

            elif "WAV" in quality:
                ext = "wav"

            elif "M4A" in quality:
                ext = "m4a"

            else:
                ext = "mp3"

            final_name = f"{title}.{ext}"

            self.progress_signal.emit(
                self.task["id"],
                100.0,
                "0 KB/s",
                "00m 00s",
                self.task.get("size", "Completed"),
                "Completed",
                final_name
            )

            self.finished_signal.emit(
                self.task["id"], True, "Completed"
            )
