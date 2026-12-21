"""Read-only test with the book's 0.8 threshold. No clicks or saved screenshots."""
import time
from pathlib import Path
import pyautogui as gui

folder = Path(__file__).resolve().parent
names = ("button","screen","battle_start","levelup","event","result","home","close","missing_button")
print("3秒後から約30秒間、メイン画面を調べます。ゲームを手動で操作してください。")
time.sleep(3)
deadline = time.monotonic()+30
previous = None
while time.monotonic()<deadline:
    image = gui.screenshot()
    found = []
    for name in names:
        filename = name+".png"
        try:
            if gui.locate(str(folder/filename), image, confidence=0.8) is not None:
                found.append(filename)
        except gui.ImageNotFoundException:
            pass
    if found != previous:
        print(" / ".join(found) or "該当なし",flush=True)
        previous = found
    time.sleep(0.3)

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 SkyLoop contributors
# See LICENSE for the MIT License text.
