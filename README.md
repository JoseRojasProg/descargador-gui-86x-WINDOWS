# Descargador de Videos — 32 bits portable

Versión para equipos **i686 / i386** sin depender de Flet (Flutter solo ofrece binarios de 64 bits).

Interfaz: **CustomTkinter** + núcleo compartido en `../shared/` (paleta POD, yt-dlp).

## Requisitos en la máquina de desarrollo (p. ej. Toshiba 32 bits)

```bash
sudo apt install python3 python3-venv python3-tk ffmpeg
cd descargador_gui_32
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt pyinstaller
```

## Ejecutar desde código

```bash
source venv/bin/activate
python main.py
```

## Generar ejecutable portable

```bash
source venv/bin/activate
python empaquetar.py
```

Resultado: `dist/DescargadorVideos/` — carpeta que puedes comprimir en `.zip` y copiar a cualquier PC de 32 bits (Linux o Windows según donde hayas empaquetado).

- Coloca `cookies.txt` junto al ejecutable para contenido privado.
- Sin FFmpeg en el sistema: modo WhatsApp (480p) sí; HD y MP3 pueden fallar.

## Diferencia con la versión 64 bits (Flet)

| | `descargador_gui_64` | `descargador_gui_32` |
|---|----------------------|----------------------|
| UI | Flet / Flutter | CustomTkinter |
| Portable 32 bits | No | Sí |
| Tamaño aprox. | 40–80 MB | ~25–45 MB |
