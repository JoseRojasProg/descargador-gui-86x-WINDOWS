#!/usr/bin/env python3
"""
Descargador de Videos — GUI (64 bits portable)
Proyecto Ola Digital · CustomTkinter · Python 3.12
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog
import subprocess
import webbrowser
import customtkinter as ctk
from PIL import Image, ImageTk
import shutil
import re
import yt_dlp

# ─────────────────────────────────────────────
#  RUTAS
# ─────────────────────────────────────────────
if getattr(sys, 'frozen', False):
    _ROOT = sys._MEIPASS
else:
    _ROOT = os.path.dirname(os.path.realpath(__file__))

_ASSETS = os.path.join(_ROOT, "assets")

# ─────────────────────────────────────────────
#  FFMPEG — buscar primero en assets/bin/
# ─────────────────────────────────────────────


def _configurar_ffmpeg():
    sufijo = ".exe" if sys.platform == "win32" else ""
    ffmpeg_bundle = os.path.join(_ROOT, "assets", "bin", f"ffmpeg{sufijo}")
    if os.path.exists(ffmpeg_bundle):
        bin_dir = os.path.dirname(ffmpeg_bundle)
        os.environ["PATH"] = bin_dir + os.pathsep + os.environ.get("PATH", "")
        return True
    return shutil.which("ffmpeg") is not None


_FFMPEG_OK = _configurar_ffmpeg()

# ─────────────────────────────────────────────
#  PALETA OLA DIGITAL
# ─────────────────────────────────────────────
OLA = "#4ECDC4"
SURFISTA = "#E87722"
MAREA = "#2E6DA4"
BG = "#0F1923"
SURF = "#162030"
PANEL = "#1C2B3A"
CARD = "#1F3245"
BOR = "#2A4060"
TXT = "#F5F7FA"
MUT = "#D4F6F9"
HINT = "#4A6A88"
ERR = "#E05050"
PILL_SEL = "#1A3A4A"
BLANCO = "#FFFFFF"

# ─────────────────────────────────────────────
#  UTILIDADES
# ─────────────────────────────────────────────


def fmt_bytes(n):
    if n is None:
        return "?"
    v = float(n)
    for u in ['B', 'KB', 'MB', 'GB']:
        if v < 1024:
            return f"{v:.1f} {u}"
        v /= 1024
    return f"{v:.1f} GB"


def fmt_eta(eta):
    if eta is None or eta < 0:
        return ""
    if eta < 60:
        return f"ETA {eta:.0f}s"
    if eta < 3600:
        return f"ETA {eta//60}m {eta % 60:.0f}s"
    return f"ETA {eta//3600}h {(eta % 3600)//60}m"


def normalizar_url(url):
    if "facebook.com" in url:
        m = re.search(r'(\d{10,20})', url)
        if m:
            return f"https://www.facebook.com/watch/?v={m.group(1)}"
    return url


def sanitizar_nombre(nombre):
    """
    Sanitiza un nombre de archivo eliminando caracteres inválidos
    y limitando la longitud para Windows.
    """
    # Caracteres inválidos en Windows: \ / : * ? " < > |
    caracteres_invalidos = r'[<>:"/\\|?*]'

    # Reemplazar caracteres inválidos por guión bajo
    nombre_sanitizado = re.sub(caracteres_invalidos, '_', nombre)

    # Eliminar caracteres de control
    nombre_sanitizado = re.sub(r'[\x00-\x1f\x7f]', '', nombre_sanitizado)

    # Eliminar espacios al inicio y final
    nombre_sanitizado = nombre_sanitizado.strip()

    # Si queda vacío, usar nombre genérico
    if not nombre_sanitizado:
        nombre_sanitizado = "video"

    # Limitar a 200 caracteres (seguro para Windows)
    # Windows tiene límite de 255, pero dejamos margen
    if len(nombre_sanitizado) > 200:
        nombre_sanitizado = nombre_sanitizado[:200]

    return nombre_sanitizado


POD_URL = "https://proyectooladigital.github.io/proyecto-ola-digital/"

# ─────────────────────────────────────────────
#  APP
# ─────────────────────────────────────────────


class DescargadorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.title("Descargador de Videos")
        self.geometry("560x700")
        self.minsize(520, 640)
        self.configure(fg_color=BG)

        # Icono de ventana
        logo_path = os.path.join(_ASSETS, "logo_POD.png")
        self._logo_pil = None
        if os.path.exists(logo_path):
            try:
                self._logo_pil = Image.open(logo_path)
                self.iconphoto(False, ImageTk.PhotoImage(self._logo_pil))
            except Exception:
                pass

        self.carpeta = os.path.join(os.path.expanduser("~"), "Downloads")
        self.modo = "1"
        self.bajando = False
        self.listo = False
        self.pills = []
        self._footer_imgs = []

        self._build_ui()
        self._centrar()

    def _centrar(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 560) // 2
        y = (self.winfo_screenheight() - 700) // 2
        self.geometry(f"560x700+{x}+{y}")

    def _ui(self, fn):
        self.after(0, fn)

    # ─────────────────────────────────────────
    #  CONSTRUCCIÓN UI
    # ─────────────────────────────────────────
    def _build_ui(self):
        # ── HEADER ──────────────────────────
        header = ctk.CTkFrame(self, fg_color=SURF, corner_radius=0, height=90)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Ícono play
        play = ctk.CTkFrame(header, fg_color=SURFISTA,
                            corner_radius=8, width=44, height=44)
        play.pack(side="left", padx=(16, 10), pady=14)
        play.pack_propagate(False)
        ctk.CTkLabel(play, text="▶", font=ctk.CTkFont(size=18),
                     text_color=BLANCO).place(relx=0.5, rely=0.5, anchor="center")

        # Textos
        txt_col = ctk.CTkFrame(header, fg_color="transparent")
        txt_col.pack(side="left", fill="y", expand=True)
        ctk.CTkLabel(txt_col, text="DESCARGADOR DE VIDEOS",
                     font=ctk.CTkFont(size=26, weight="bold"),
                     text_color=OLA).pack(anchor="w", pady=(14, 0))
        sub = ctk.CTkFrame(txt_col, fg_color="transparent")
        sub.pack(anchor="w")
        ctk.CTkLabel(sub, text="YouTube · Facebook · Instagram · X · TikTok",
                     font=ctk.CTkFont(size=16), text_color=MUT).pack(side="left")
        ctk.CTkLabel(sub, text=" · v2.0",
                     font=ctk.CTkFont(size=16, weight="bold"),
                     text_color=OLA).pack(side="left")

        # Logo POD clickeable
        if self._logo_pil:
            try:
                self._logo_ctk = ctk.CTkImage(
                    light_image=self._logo_pil,
                    dark_image=self._logo_pil, size=(70, 70))
                ctk.CTkButton(
                    header, image=self._logo_ctk, text="",
                    width=70, height=70, fg_color="transparent",
                    hover_color=PANEL, corner_radius=8,
                    command=lambda: webbrowser.open(POD_URL),
                ).pack(side="right", padx=(0, 14), pady=6)
            except Exception:
                pass

        # ── CUERPO ──────────────────────────
        body = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        body.pack(fill="both", expand=True, padx=24, pady=18)

        # — ENLACE —
        self._sec_label(body, "ENLACE")
        url_row = ctk.CTkFrame(body, fg_color="transparent")
        url_row.pack(fill="x", pady=(0, 14))

        url_inner = ctk.CTkFrame(url_row, fg_color=PANEL, corner_radius=8,
                                 border_width=1, border_color=BOR)
        url_inner.pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkLabel(url_inner, text="🔗", font=ctk.CTkFont(size=16),
                     text_color=HINT).pack(side="left", padx=(10, 0))
        self.url_field = ctk.CTkEntry(
            url_inner, placeholder_text="Pega el enlace aquí…",
            fg_color="transparent", border_width=0,
            text_color=TXT, placeholder_text_color=HINT,
            font=ctk.CTkFont(size=17))
        self.url_field.pack(side="left", fill="x",
                            expand=True, padx=(4, 8), pady=8)
        self._menu_contextual(self.url_field)

        ctk.CTkButton(url_row, text="✕", width=36, height=36,
                      fg_color=PANEL, hover_color=BOR,
                      text_color=MUT, corner_radius=8,
                      command=self._limpiar).pack(side="right")

        # — FORMATO —
        self._sec_label(body, "FORMATO")
        pills_row = ctk.CTkFrame(body, fg_color="transparent")
        pills_row.pack(pady=(0, 14))

        modos = [
            ("1", "HD",  "HD",        "Alta calidad"),
            ("2", "📱",  "WhatsApp",  "Ligero 480p"),
            ("3", "♪",  "MP3",       "Solo audio"),
        ]
        for val, ico, corto, desc in modos:
            card = ctk.CTkFrame(pills_row, fg_color=PANEL, corner_radius=10,
                                border_width=2, border_color=BOR,
                                width=155, height=98)
            card.val = val
            card.pack(side="left", padx=(0 if not self.pills else 8, 0))
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=ico,
                         font=ctk.CTkFont(size=20), text_color=OLA).pack(pady=(10, 2))
            ctk.CTkLabel(card, text=corto,
                         font=ctk.CTkFont(size=16, weight="bold"),
                         text_color=TXT).pack()
            ctk.CTkLabel(card, text=desc,
                         font=ctk.CTkFont(size=13), text_color=MUT).pack()
            for w in [card] + list(card.winfo_children()):
                w.bind("<Button-1>", lambda e, v=val: self._select_pill(v))
            self.pills.append(card)
        self._select_pill("1")

        # — DESTINO —
        self._sec_label(body, "DESTINO")
        dest_row = ctk.CTkFrame(body, fg_color="transparent")
        dest_row.pack(fill="x", pady=(0, 4))
        ctk.CTkLabel(dest_row, text="🗁", font=ctk.CTkFont(size=17),
                     text_color=MUT).pack(side="left", padx=(0, 6))
        self.lbl_carpeta = ctk.CTkLabel(dest_row, text=self.carpeta,
                                        font=ctk.CTkFont(size=17),
                                        text_color=MUT, anchor="w")
        self.lbl_carpeta.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(dest_row, text="ELEGIR", width=90, height=36,
                      fg_color="transparent", border_width=1, border_color=OLA,
                      text_color=OLA, hover_color=PANEL, corner_radius=6,
                      font=ctk.CTkFont(size=16, weight="bold"),
                      command=self._pick_dir).pack(side="right")

        # ── SEPARADOR ──
        ctk.CTkFrame(body, fg_color=HINT, height=2,
                     corner_radius=0).pack(fill="x", pady=(10, 10))

        # — Aviso FFmpeg —
        if not _FFMPEG_OK:
            av = ctk.CTkFrame(body, fg_color="#2A1A0A", border_width=1,
                              border_color="#5A3A10", corner_radius=6)
            av.pack(fill="x", pady=(0, 10))
            ctk.CTkLabel(av, text="⚠ FFmpeg no detectado — HD y MP3 pueden fallar",
                         font=ctk.CTkFont(size=11), text_color=TXT).pack(padx=12, pady=6)

        # — Info video —
        self.info_box = ctk.CTkFrame(body, fg_color=CARD, border_width=1,
                                     border_color=OLA, corner_radius=8)
        self.info_titulo = ctk.CTkLabel(self.info_box, text="",
                                        font=ctk.CTkFont(size=12), text_color=TXT, anchor="w")
        self.info_titulo.pack(fill="x", padx=14, pady=(8, 2))
        meta = ctk.CTkFrame(self.info_box, fg_color="transparent")
        meta.pack(fill="x", padx=14, pady=(0, 8))
        self.info_dur = ctk.CTkLabel(
            meta, text="", font=ctk.CTkFont(size=10), text_color=MUT)
        self.info_dur.pack(side="left")
        self.info_tam = ctk.CTkLabel(
            meta, text="", font=ctk.CTkFont(size=10), text_color=MUT)
        self.info_tam.pack(side="left", padx=12)

        # — BOTÓN DESCARGAR —
        self.btn = ctk.CTkButton(
            body, text="DESCARGAR", height=52,
            fg_color=SURFISTA, hover_color="#D06010",
            text_color=BLANCO,
            font=ctk.CTkFont(size=21, weight="bold"),
            corner_radius=8, command=self._on_accion)
        self.btn.pack(fill="x", pady=(0, 6))

        # ── PROGRESO (SIEMPRE CREADOS, OCULTOS POR DEFECTO) ──
        self.progress = ctk.CTkProgressBar(body, progress_color=SURFISTA,
                                           fg_color=BOR, height=6, corner_radius=3)
        self.progress.pack(fill="x", pady=(4, 2))
        self.progress.set(0)
        self.progress.visible = False
        self.progress.pack_forget()  # Oculto inicialmente

        self.lbl_pct = ctk.CTkLabel(body, text="",
                                    font=ctk.CTkFont(size=28, weight="bold"),
                                    text_color=SURFISTA)
        self.lbl_pct.pack()
        self.lbl_pct.visible = False
        self.lbl_pct.pack_forget()  # Oculto inicialmente

        self.lbl_vel = ctk.CTkLabel(
            body, text="", font=ctk.CTkFont(size=18), text_color=MUT)
        self.lbl_vel.pack()
        self.lbl_vel.visible = False
        self.lbl_vel.pack_forget()  # Oculto inicialmente

        self.lbl_estado = ctk.CTkLabel(
            body, text="", font=ctk.CTkFont(size=18), text_color=MUT)
        self.lbl_estado.pack(pady=(2, 0))
        self.lbl_estado.visible = False
        self.lbl_estado.pack_forget()  # Oculto inicialmente

        # ── FOOTER ──────────────────────────
        footer = ctk.CTkFrame(self, fg_color=SURF, corner_radius=0, height=58)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        ctk.CTkFrame(footer, fg_color=OLA, height=2,
                     corner_radius=0).pack(fill="x", side="top")

        iconos_row = ctk.CTkFrame(footer, fg_color="transparent")
        iconos_row.place(relx=0.5, rely=0.58, anchor="center")

        redes = [
            ("logo_instagram.png", "https://www.instagram.com/proyectooladigital/"),
            ("logo_telegram.png",  "https://t.me/ProyectoOlaDigital"),
            ("logo_tiktok.png",    "https://www.tiktok.com/@proyectooladigita"),
            ("logo_facebook.png",  "https://www.facebook.com/ProyectoOlaDigital/"),
            ("logo_x.png",         "https://x.com/Proy_oladigital"),
        ]
        for archivo, url in redes:
            ruta = os.path.join(_ASSETS, archivo)
            if not os.path.exists(ruta):
                continue
            try:
                tam = 26 if "logo_x" in archivo else 30
                img = ctk.CTkImage(light_image=Image.open(ruta),
                                   dark_image=Image.open(ruta), size=(tam, tam))
                self._footer_imgs.append(img)
                ctk.CTkButton(iconos_row, image=img, text="", width=46, height=46,
                              fg_color="transparent", hover_color=PANEL, corner_radius=8,
                              command=lambda u=url: webbrowser.open(u)).pack(side="left", padx=4)
            except Exception:
                pass

    # ─────────────────────────────────────────
    #  HELPERS UI
    # ─────────────────────────────────────────
    def _sec_label(self, parent, texto):
        ctk.CTkLabel(parent, text=texto,
                     font=ctk.CTkFont(size=14, weight="bold"),
                     text_color=MUT).pack(anchor="w", pady=(0, 6))

    def _select_pill(self, val):
        self.modo = val
        for p in self.pills:
            activo = p.val == val
            p.configure(
                fg_color=PILL_SEL if activo else PANEL,
                border_color=OLA if activo else BOR)
            for w in p.winfo_children():
                try:
                    w.configure(fg_color=PILL_SEL if activo else PANEL)
                except Exception:
                    pass

    def _pick_dir(self):
        """Abrir selector de carpeta (mejorado para Linux y Windows)"""
        def _abrir():
            d = None
            seleccionado = False

            if sys.platform == "win32":
                # Windows: usa el diálogo nativo de Windows
                root = tk.Tk()
                root.withdraw()
                root.wm_attributes('-topmost', True)
                d = filedialog.askdirectory(
                    initialdir=self.carpeta, parent=root)
                root.destroy()
                if d:
                    seleccionado = True

            else:
                # Linux: intentar usar zenity PRIMERO
                if shutil.which("zenity"):
                    try:
                        cmd = [
                            "zenity", "--file-selection",
                            "--directory",
                            "--title=Seleccionar carpeta de destino",
                            f"--filename={self.carpeta}",
                            "--width=800",
                            "--height=600"
                        ]
                        result = subprocess.run(
                            cmd, capture_output=True, text=True)

                        # Código de retorno 0 = OK, 1 = Cancelado, -1 = Error
                        if result.returncode == 0 and result.stdout.strip():
                            d = result.stdout.strip()
                            seleccionado = True
                        elif result.returncode == 1:
                            # Usuario canceló explícitamente, NO mostrar Tkinter
                            return
                        # Si returncode es otro, algo falló, usar Tkinter

                    except Exception as e:
                        # Zenity falló (no está instalado o error)
                        print(f"Zenity falló: {e}, usando Tkinter...")
                        pass

                # Si zenity no está disponible O falló, usar Tkinter como fallback
                if not seleccionado and d is None:
                    root = tk.Tk()
                    root.withdraw()
                    root.wm_attributes('-topmost', True)
                    d = filedialog.askdirectory(
                        initialdir=self.carpeta, parent=root)
                    root.destroy()
                    if d:
                        seleccionado = True

            # Si se seleccionó una carpeta válida
            if seleccionado and d and os.path.exists(d) and os.path.isdir(d):
                self.carpeta = d
                self._ui(lambda: self.lbl_carpeta.configure(text=d))

        threading.Thread(target=_abrir, daemon=True).start()

    def _limpiar(self):
        """Limpia completamente la interfaz para una nueva descarga"""
        if self.bajando:
            return
        self.url_field.delete(0, "end")
        self.info_box.pack_forget()

        # Ocultar elementos de progreso
        self._ocultar_progreso()

        self.btn.configure(text="DESCARGAR", state="normal", fg_color=SURFISTA)
        self.listo = False

    def _ocultar_progreso(self):
        """Oculta todos los elementos de progreso"""
        self.progress.pack_forget()
        self.progress.visible = False
        self.lbl_pct.pack_forget()
        self.lbl_pct.visible = False
        self.lbl_vel.pack_forget()
        self.lbl_vel.visible = False
        self.lbl_estado.pack_forget()
        self.lbl_estado.visible = False

    def _mostrar_progreso(self):
        """Muestra y resetea los elementos de progreso sin saltos"""
        # Mostrar y resetear barra de progreso
        self.progress.pack(fill="x", pady=(4, 2))
        self.progress.set(0)
        self.progress.visible = True

        # Mostrar y resetear porcentaje
        self.lbl_pct.pack()
        self.lbl_pct.configure(text="0%", text_color=SURFISTA,
                               font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_pct.visible = True

        # Mostrar y resetear velocidad
        self.lbl_vel.pack()
        self.lbl_vel.configure(text="")
        self.lbl_vel.visible = True

        # Mostrar y resetear estado
        self.lbl_estado.pack(pady=(2, 0))
        self.lbl_estado.configure(
            text="Obteniendo información…", text_color=MUT)
        self.lbl_estado.visible = True

    def _menu_contextual(self, widget):
        menu = tk.Menu(self, tearoff=0, bg=PANEL, fg=TXT,
                       activebackground=OLA, activeforeground=BLANCO)

        def _pegar():
            try:
                texto = self.clipboard_get()
                widget.delete(0, "end")
                widget.insert(0, texto)
            except Exception:
                pass
        menu.add_command(label="Pegar", command=_pegar)
        widget.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))

    # ─────────────────────────────────────────
    #  LÓGICA DE DESCARGA
    # ─────────────────────────────────────────
    def _on_accion(self):
        url = self.url_field.get().strip()
        if not url:
            return
        if self.bajando:
            return
        if self.listo:
            self._limpiar()
            return

        # Resetear todo antes de comenzar (sin saltos)
        self.progress.set(0)
        self.lbl_pct.configure(text="0%", text_color=SURFISTA,
                               font=ctk.CTkFont(size=28, weight="bold"))
        self.lbl_vel.configure(text="")
        self.lbl_estado.configure(
            text="Obteniendo información…", text_color=MUT)

        self.bajando = True
        self.btn.configure(
            state="disabled", text="DESCARGANDO…", fg_color=MAREA)
        self._mostrar_progreso()
        threading.Thread(target=self._worker, args=(url,), daemon=True).start()

    def _build_opts(self, url):
        m = self.modo
        dest = self.carpeta
        os.makedirs(dest, exist_ok=True)

        if m == "2":
            tag, fmt, post = "[WA]", "bestvideo[height<=480][vcodec^=avc]+bestaudio/best[height<=480]/best", []
        elif m == "3":
            tag, fmt, post = "[MP3]", "bestaudio/best", [
                {'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'}]
        else:
            tag, fmt, post = "[HD]", "bestvideo+bestaudio/best", []

        # Hook para sanitizar el título durante la descarga
        def sanitize_title(d):
            if d.get('status') == 'downloading' and 'title' in d:
                d['title'] = sanitizar_nombre(d['title'])

        opts = {
            'format': fmt,
            'outtmpl': os.path.join(dest, f'%(title).150s {tag}.%(ext)s'),
            'nocheckcertificate': True,
            'merge_output_format': 'mp4',
            'postprocessors': post,
            'quiet': True,
            'no_warnings': False,
            'extractor_args': {
                'youtube': {'player_client': ['web', 'android'],
                            'player_skip': ['webpage', 'configs']},
                'facebook': {'rewrite_display_id': True},
            },
            'progress_hooks': [sanitize_title],  # Sanitizar en tiempo real
        }

        cookie_path = os.path.join(_ROOT, "cookies.txt")
        if os.path.exists(cookie_path):
            opts['cookiefile'] = cookie_path
        return opts, tag, dest

    def _worker(self, url_raw):
        url = normalizar_url(url_raw)
        opts, tag, dest = self._build_opts(url)

        # Info del video
        try:
            info_opts = {**opts, 'quiet': True,
                         'no_warnings': True, 'progress_hooks': []}
            with yt_dlp.YoutubeDL(info_opts) as ydl:
                info = ydl.extract_info(url, download=False)
            titulo = sanitizar_nombre(info.get('title') or 'Sin título')[:55]
            dur = info.get('duration')
            dur_str = f"⏱ {dur//60}:{dur % 60:02d}" if dur else ""
            tam = info.get('filesize') or info.get('filesize_approx')
            tam_str = f"📦 {fmt_bytes(tam)}" if tam else ""

            def _show_info():
                self.info_titulo.configure(text=titulo)
                self.info_dur.configure(text=dur_str)
                self.info_tam.configure(text=tam_str)
                self.info_box.pack(fill="x", pady=(
                    0, 10), before=self.progress)
            self._ui(_show_info)
        except Exception:
            pass

        # Hook de progreso
        def hook(d):
            if d['status'] == 'downloading':
                total = d.get('total_bytes') or d.get(
                    'total_bytes_estimate') or 0
                dl = d.get('downloaded_bytes', 0)
                pct = dl / total if total > 0 else 0
                vel = d.get('speed')
                eta = d.get('eta')

                def _upd():
                    self.progress.set(pct)
                    self.lbl_pct.configure(
                        text=f"{pct*100:.1f}%",
                        text_color=SURFISTA,
                        font=ctk.CTkFont(size=32, weight="bold"))
                    self.lbl_vel.configure(
                        text=f"{fmt_bytes(vel)}/s  {fmt_eta(eta)}" if vel else "",
                        font=ctk.CTkFont(size=18))
                self._ui(_upd)
            elif d['status'] == 'finished':
                self._ui(lambda: self.lbl_estado.configure(
                    text="⚙ Procesando…"))

        opts['progress_hooks'] = [hook]

        # Descarga
        try:
            self._ui(lambda: self.lbl_estado.configure(
                text=f"Descargando {tag}…", text_color=MUT))
            with yt_dlp.YoutubeDL(opts) as ydl:
                ydl.download([url])

            def _ok():
                self.progress.set(1.0)
                self.progress.configure(progress_color=OLA)
                self.lbl_pct.configure(text="100%",
                                       text_color=SURFISTA,
                                       font=ctk.CTkFont(size=32, weight="bold"))
                self.lbl_vel.configure(text="")
                self.lbl_estado.configure(text=f"✓ Guardado en: {dest}",
                                          text_color=OLA,
                                          font=ctk.CTkFont(size=18))
                self.btn.configure(state="normal",
                                   text="✓ LISTO — clic para nueva descarga",
                                   fg_color=OLA)
                self.listo = True
            self._ui(_ok)
        except Exception as ex:
            def _err():
                self.lbl_estado.configure(text=f"✗ {ex}",
                                          text_color=ERR,
                                          font=ctk.CTkFont(size=18))
                self.btn.configure(
                    state="normal", text="REINTENTAR", fg_color=ERR)
            self._ui(_err)
        finally:
            self.bajando = False


if __name__ == "__main__":
    app = DescargadorApp()
    app.mainloop()
