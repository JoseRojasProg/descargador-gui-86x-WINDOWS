"""
Paleta y assets — Proyecto Ola Digital (POD).
Uso compartido entre descargador_gui_32, descargador_gui_64 y móvil.
"""

import os
import sys

# ── Paleta primaria ──
OCEANO = "#1A3A5C"
MAREA = "#2E6DA4"
OLA = "#4ECDC4"
SURFISTA = "#E87722"

# ── Paleta de soporte ──
BRISA = "#D4F6F9"
ESPUMA = "#F5F7FA"
ROCA = "#5A6475"
PROFUNDO = "#1A1A2E"

# ── Semántica UI (modo oscuro) ──
BG = PROFUNDO
HEADER = OCEANO
FOOTER = OCEANO
PANEL = "#1E3250"
CARD = "#243B55"
BORDER = "#3D5A80"
HINT = ROCA
TXT = ESPUMA
MUT = BRISA
PILL_SEL = "#1A4A5C"
ERR = "#E05050"
BLANCO = "#FFFFFF"

APP_TITLE = "Descargador de Videos"
APP_SUBTITLE = "YouTube · Facebook · Instagram · X · TikTok"
FOOTER_LEFT = "cookies.txt en la misma carpeta para contenido privado"
FOOTER_RIGHT = "yt-dlp · Proyecto Ola Digital"


def _base_dir():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    return os.path.dirname(os.path.realpath(__file__))


def _assets_dir():
    # Si está congelado por PyInstaller, los assets se mapean directo en la raíz de _MEIPASS
    if getattr(sys, "frozen", False):
        ruta_congelada = os.path.join(_base_dir(), "assets")
        if os.path.exists(ruta_congelada):
            return ruta_congelada
            
    # Si corre en modo normal de desarrollo, entra a la carpeta shared/assets
    return os.path.join(_base_dir(), "assets")


def logo_path(variant="fondonegro"):
    """variant: 'fondonegro' (UI oscura) | 'fondoazul' (splash/docs)."""
    name = {
        "fondonegro": "logo_fondonegro.png",
        "fondoazul": "logo_fondoazul.png",
    }.get(variant, "logo_fondonegro.png")
    return os.path.join(_assets_dir(), name)