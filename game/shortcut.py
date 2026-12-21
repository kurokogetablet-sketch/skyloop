"""Create one optional shortcut, without replacing an existing one."""
import os
import sys
import subprocess
from pathlib import Path

def main():
    if sys.platform != "win32":
        print("Windows 専用です。")
        return
    folder = Path(__file__).resolve().parent
    exe = Path(sys.executable).with_name("pythonw.exe")
    if not exe.is_file():
        exe = Path(sys.executable)
    command = r"""
$ErrorActionPreference = 'Stop'
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
if (!$desktop) { throw 'Desktop not found' }
$file = Join-Path $desktop 'Sky Loop RPG.lnk'
if (Test-Path -LiteralPath $file) { throw 'Sky Loop RPG.lnk already exists' }
$link = (New-Object -ComObject WScript.Shell).CreateShortcut($file)
$link.TargetPath = $env:SKY_PY
$link.WorkingDirectory = $env:SKY_FOLDER
$link.Arguments = '"'+(Join-Path $env:SKY_FOLDER 'game.py')+'" 3'
$link.IconLocation = (Join-Path $env:SKY_FOLDER 'art\sky.ico') + ',0'
$link.Save()
"""
    subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",command],
                   env=dict(os.environ, SKY_FOLDER=str(folder), SKY_PY=str(exe)),check=True)
    print("デスクトップに Sky Loop RPG を作成しました。")

if __name__ == "__main__":
    main()

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 SkyLoop contributors
# See LICENSE for the MIT License text.
