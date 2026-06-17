"""
Lógica de descarga — yt-dlp centralizado.
Cuando una plataforma cambia, corregir aquí (y/o actualizar yt-dlp).
"""

import os
import re
import shutil
from dataclasses import dataclass

import yt_dlp

# Modos: "1" HD, "2" WhatsApp, "3" MP3
MODOS = {
    "1": {"tag": "[HD]", "label": "HD", "needs_ffmpeg": True},
    "2": {"tag": "[WA]", "label": "WhatsApp", "needs_ffmpeg": False},
    "3": {"tag": "[MP3]", "label": "MP3", "needs_ffmpeg": True},
}


def ffmpeg_ok():
    return shutil.which("ffmpeg") is not None


def fmt_bytes(b):
    if b is None:
        return "?"
    for u in ("B", "KB", "MB", "GB"):
        if b < 1024:
            return f"{b:.1f} {u}"
        b /= 1024
    return f"{b:.1f} GB"


def _extraer_id(url):
    m = re.search(r"(\d{10,20})", url)
    return m.group(1) if m else None


def normalizar_url(url_raw):
    if "facebook.com" in url_raw:
        vid = _extraer_id(url_raw)
        if vid:
            return f"https://www.facebook.com/watch/?v={vid}"
    return url_raw


def cookies_path(app_dir):
    path = os.path.join(app_dir, "cookies.txt")
    return path if os.path.exists(path) else None


def _format_and_post(modo):
    if modo == "2":
        return (
            "bestvideo[height<=480][vcodec^=avc]+bestaudio/best[height<=480]/best",
            [],
        )
    if modo == "3":
        return (
            "bestaudio/best",
            [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }],
        )
    return ("bestvideo+bestaudio/best", [])


def build_ydl_opts(modo, dest, progress_hooks=None, cookie_file=None):
    """Construye opciones yt-dlp. Ajustar extractor_args aquí si falla una red."""
    meta = MODOS.get(modo, MODOS["1"])
    fmt, post = _format_and_post(modo)
    tag = meta["tag"]

    opts = {
        "format": fmt,
        "outtmpl": os.path.join(dest, f"%(title).200s {tag}.%(ext)s"),
        "nocheckcertificate": True,
        "merge_output_format": "mp4",
        "progress_hooks": progress_hooks or [],
        "postprocessors": post,
        "quiet": True,
        "no_warnings": False,
        "extractor_args": {
            "youtube": {
                "player_client": ["web", "android"],
                "player_skip": ["webpage", "configs"],
            },
            "facebook": {"rewrite_display_id": True},
        },
    }
    if cookie_file:
        opts["cookiefile"] = cookie_file
    return opts, tag


def apply_playlist_range(ydl_opts, rango_ini, rango_fin):
    ini = (rango_ini or "").strip()
    fin = (rango_fin or "").strip()
    if ini and fin:
        ydl_opts["playlist_items"] = f"{ini}-{fin}"
    elif ini:
        ydl_opts["playlist_items"] = f"{ini}-"


@dataclass
class MediaInfo:
    title: str
    duration_str: str
    size_str: str
    is_playlist: bool
    playlist_count: int = 0


def fetch_info(url, ydl_opts_base):
    """Metadatos sin descargar. Lanza excepción si yt-dlp falla."""
    opts = {**ydl_opts_base, "quiet": True, "no_warnings": True, "progress_hooks": []}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)

    titulo = info.get("title", "Sin título")
    dur = info.get("duration")
    entries = info.get("entries")

    if entries:
        n = len(list(entries))
        return MediaInfo(
            title=titulo,
            duration_str=f"{n} videos",
            size_str="",
            is_playlist=True,
            playlist_count=n,
        )

    tam = info.get("filesize") or info.get("filesize_approx")
    ds = f"{dur // 60}:{dur % 60:02d}" if dur else "--:--"
    return MediaInfo(
        title=titulo,
        duration_str=ds,
        size_str=fmt_bytes(tam),
        is_playlist=False,
    )


def clear_ytdlp_cache():
    with yt_dlp.YoutubeDL({"quiet": True}) as yc:
        yc.cache.remove()


def download(url, ydl_opts):
    yt_dlp.YoutubeDL(ydl_opts).download([url])
