"""Gera dist/PeeSimulator.exe com o PyInstaller.

    pip install pyinstaller
    python build.py
"""

import os
import struct
from pathlib import Path

import PyInstaller.__main__

ROOT = Path(__file__).resolve().parent


def make_icon(png, ico):
    """Um .ico pode simplesmente embutir um PNG (aqui, de até 256x256)."""
    data = png.read_bytes()
    width, height = struct.unpack(">II", data[16:24])
    header = struct.pack("<HHH", 0, 1, 1)
    entry = struct.pack(
        "<BBBBHHII", width % 256, height % 256, 0, 0, 1, 32, len(data), 6 + 16
    )
    ico.write_bytes(header + entry + data)


def main():
    work = ROOT / "build"
    work.mkdir(exist_ok=True)
    icon = work / "icon.ico"
    make_icon(ROOT / "assets" / "img" / "icon.png", icon)
    PyInstaller.__main__.run([
        str(ROOT / "main.py"),
        "--name=PeeSimulator",
        "--onefile",
        "--windowed",  # sem janela de console
        "--noconfirm",
        "--clean",
        f"--icon={icon}",
        f"--add-data={ROOT / 'assets'}{os.pathsep}assets",
        f"--distpath={ROOT / 'dist'}",
        f"--workpath={work}",
        f"--specpath={work}",
    ])


if __name__ == "__main__":
    main()
