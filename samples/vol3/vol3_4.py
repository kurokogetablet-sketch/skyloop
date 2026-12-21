import time
from pathlib import Path
import pyautogui as gui

folder = Path(__file__).resolve().parent

def locate(name, confidence=0.8):
    path = folder / name
    try:
        return gui.locateCenterOnScreen(
            str(path), confidence=confidence
        )
    except gui.ImageNotFoundException:
        return None

def wait_for(check, seconds, label):
    limit = time.monotonic() + seconds
    while time.monotonic() < limit:
        value = check()
        if value:
            return value
        time.sleep(0.3)
    raise TimeoutError(label + "：時間切れ")

def target():
    return locate("missing_button.png")

try:
    print(wait_for(target, 5, "画像の確認"))
except TimeoutError as error:
    print(error)

# SPDX-License-Identifier: MIT
# MIT License
#
# Copyright (c) 2026 SkyLoop contributors
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
