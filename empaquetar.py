#!/usr/bin/env python3
"""
EMPAQUETADOR MEJORADO — Proyecto Ola Digital (64 bits)
Genera DownloadVideoWin.exe - Un solo archivo portable con todo incluido
"""

import os
import sys
import subprocess
import platform


def limpiar_pantalla():
    os.system('clear' if os.name == 'posix' else 'cls')


def empaquetar():
    limpiar_pantalla()
    print("=" * 70)
    print(" ⚡ EMPAQUETADOR PORTABLE - PROYECTO OLA DIGITAL ⚡")
    print("=" * 70)
    print(f" Sistema: {platform.system()} {platform.architecture()[0]}")
    print(f" Python: {platform.python_version()}")
    print(f" Ejecutable: DownloadVideoWin.exe\n")

    # Determinar rutas
    base_dir = os.path.dirname(os.path.realpath(__file__))
    assets_dir = os.path.join(base_dir, "assets")
    bin_dir = os.path.join(assets_dir, "bin")
    main_script = os.path.join(base_dir, "main.py")

    print(f"📁 Directorio Base: {base_dir}")
    print(f"🎨 Recursos: {assets_dir}")

    # Verificar main.py
    if not os.path.exists(main_script):
        print(f"❌ ERROR: No se encuentra {main_script}")
        sys.exit(1)

    # Verificar FFmpeg
    ffmpeg_exe = os.path.join(bin_dir, "ffmpeg.exe")
    if not os.path.exists(ffmpeg_exe):
        print("❌ ERROR: No se encuentra ffmpeg.exe en assets/bin/")
        print("   Coloca ffmpeg.exe en assets/bin/")
        print("   Descarga desde: https://www.gyan.dev/ffmpeg/builds/")
        sys.exit(1)
    else:
        print(f"✅ FFmpeg encontrado: {ffmpeg_exe}")

    # Verificar logos necesarios
    logos_required = [
        "logo_POD.png", "logo_POD.ico",
        "logo_instagram.png", "logo_telegram.png",
        "logo_tiktok.png", "logo_facebook.png", "logo_x.png"
    ]

    logos_faltantes = []
    for logo in logos_required:
        logo_path = os.path.join(assets_dir, logo)
        if not os.path.exists(logo_path):
            logos_faltantes.append(logo)

    if logos_faltantes:
        print("\n⚠️ Logos faltantes:")
        for logo in logos_faltantes:
            print(f"   - {logo}")
        print("\nLa app funcionará sin logos, pero se verá incompleta.")
        respuesta = input("¿Continuar de todas formas? (s/n): ")
        if respuesta.lower() != 's':
            sys.exit(1)

    print("\n🚀 Configurando PyInstaller para UN SOLO ARCHIVO...")

    # Comando para UN SOLO ARCHIVO
    cmd = [
        "pyinstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name=DownloadVideoWin",
    ]

    # Añadir recursos
    if platform.system() == "Windows":
        cmd.append("--add-data=assets;assets")
    else:
        cmd.append("--add-data=assets:assets")

    # Añadir dependencias ocultas
    hidden_imports = [
        "yt_dlp",
        "yt_dlp.extractor",
        "yt_dlp.downloader",
        "customtkinter",
        "PIL",
        "PIL._imaging",
        "PIL.Image",
        "PIL.ImageTk",
    ]
    for imp in hidden_imports:
        cmd.append(f"--hidden-import={imp}")

    # Recopilar todas las dependencias completas
    for dep in ["yt_dlp", "customtkinter"]:
        cmd.append(f"--collect-all={dep}")

    # Incluir FFmpeg como binario
    if platform.system() == "Windows":
        cmd.append("--add-binary=assets\\bin\\ffmpeg.exe;.")

    # Icono del ejecutable
    if platform.system() == "Windows":
        icon_path = os.path.join(assets_dir, "logo_POD.ico")
        if os.path.exists(icon_path):
            cmd.append(f"--icon={icon_path}")
        cmd.append("--clean")

    # Archivo principal
    cmd.append(main_script)

    # Mostrar comando
    print("\n📝 Comando de PyInstaller:")
    print(" " + " ".join(cmd))
    print("\n" + "-" * 70 + "\n")

    print("⏳ Generando UN SOLO ARCHIVO: DownloadVideoWin.exe")
    print("   Esto puede tomar 5-10 minutos...\n")

    try:
        subprocess.run(cmd, check=True)

        # Verificar resultado
        exe_path = os.path.join(base_dir, "dist", "DownloadVideoWin.exe")

        if os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / (1024 * 1024)

            print("\n" + "=" * 70)
            print(" 🎉 ¡EMPAQUETADO EXITOSO! 🎉")
            print("=" * 70)
            print(f" 📁 {exe_path}")
            print(f" 📄 Tamaño: {size_mb:.1f} MB")
            print("\n📋 PARA DISTRIBUIR:")
            print("   ✅ Sube SOLO este archivo a tu web")
            print("   ✅ El usuario descarga y ejecuta directamente")
            print("   ✅ No necesita instalar Python, FFmpeg, ni nada")
            print("=" * 70)
        else:
            print("❌ Error: No se generó DownloadVideoWin.exe")

    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error durante el empaquetado: {e}")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")


def main():
    # Verificar dependencias
    print("🔍 Verificando dependencias...")

    try:
        import PyInstaller
        print(f"✅ PyInstaller versión: {PyInstaller.__version__}")
    except ImportError:
        print("❌ PyInstaller no instalado")
        print("   Instalar con: pip install pyinstaller")
        sys.exit(1)

    try:
        import yt_dlp
        print(f"✅ yt-dlp versión: {yt_dlp.version.__version__}")
    except ImportError:
        print("❌ yt-dlp no instalado")
        print("   Instalar con: pip install yt-dlp")
        sys.exit(1)

    try:
        import customtkinter
        print(f"✅ CustomTkinter versión: {customtkinter.__version__}")
    except ImportError:
        print("❌ CustomTkinter no instalado")
        print("   Instalar con: pip install customtkinter")
        sys.exit(1)

    try:
        import PIL
        print(f"✅ Pillow versión: {PIL.__version__}")
    except ImportError:
        print("❌ Pillow no instalado")
        print("   Instalar con: pip install Pillow")
        sys.exit(1)

    print("\n" + "=" * 70)
    empaquetar()


if __name__ == "__main__":
    main()
