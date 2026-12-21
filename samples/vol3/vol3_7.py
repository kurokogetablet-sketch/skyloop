import ctypes
from ctypes import wintypes as w
import time
from pathlib import Path
import pyautogui as gui

folder = Path(__file__).resolve().parent

user = ctypes.WinDLL("user32")
find = user.FindWindowW
find.argtypes = [w.LPCWSTR, w.LPCWSTR]
find.restype = w.HWND
TITLE = "練習用ゲーム"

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

front = user.GetForegroundWindow
front.argtypes = []
front.restype = w.HWND

get_rect = user.GetWindowRect
get_rect.argtypes = [w.HWND, ctypes.POINTER(w.RECT)]
get_rect.restype = w.BOOL

def game_window():
    return find(None, TITLE)

def active():
    handle = game_window()
    return handle and front() == handle

def button(hwnd, name):
    if game_window() != hwnd or front() != hwnd:
        raise RuntimeError("ゲームが手前にありません")
    rect = w.RECT()
    if not get_rect(hwnd, ctypes.byref(rect)):
        raise RuntimeError("位置を取得できません")
    point = locate(name)
    if point is None:
        return None
    if (rect.left <= point.x < rect.right
            and rect.top <= point.y < rect.bottom):
        return point
    raise RuntimeError("ゲームの外で画像を検出：" + name)

def press(hwnd, point):
    if game_window() != hwnd or front() != hwnd:
        raise RuntimeError("操作対象が変わりました")
    gui.click(point.x, point.y)

def wait_button(hwnd, name):
    def check():
        return button(hwnd, name)
    return wait_for(check, 15, name)

def battle(hwnd):
    start = wait_button(hwnd, "battle_start.png")
    press(hwnd, start)

    def check_result():
        for name in ("result.png", "levelup.png",
                     "event.png"):
            point = button(hwnd, name)
            if point is None:
                continue
            print("押します", name)
            press(hwnd, point)
            return name == "result.png"
        return False

    wait_for(check_result, 30, "戦闘結果")
    wait_button(hwnd, "home.png")

def play(hwnd, count):
    wait_button(hwnd, "home.png")
    for i in range(count):
        battle(hwnd)
        print(i + 1, "戦終了")

post = user.PostMessageW
post.argtypes = [w.HWND, w.UINT, w.WPARAM, w.LPARAM]
post.restype = w.BOOL

exists = user.IsWindow
exists.argtypes = [w.HWND]
exists.restype = w.BOOL
WM_CLOSE = 0x0010

def request_close(hwnd):
    if game_window() != hwnd or front() != hwnd:
        raise RuntimeError("終了対象が変わりました")
    if not post(hwnd, WM_CLOSE, 0, 0):
        raise RuntimeError("終了を依頼できませんでした")

def wait_closed(hwnd):
    def gone():
        return not exists(hwnd)
    wait_for(gone, 10, "ウィンドウの終了")

def finish(hwnd):
    request_close(hwnd)
    point = wait_button(hwnd, "close.png")
    press(hwnd, point)
    wait_closed(hwnd)
    print("ウィンドウが閉じました")

def launch():
    if game_window():
        raise RuntimeError("既に起動しています")
    point = locate("shortcut.png", 0.9)
    if point is None:
        raise RuntimeError("ショートカットが見つかりません")
    gui.doubleClick(point.x, point.y, interval=0.1)
    hwnd = wait_for(game_window, 30, "起動")
    print("ウィンドウを確認", hwnd)
    wait_for(active, 15, "ゲームの選択")
    return hwnd

def main():
    hwnd = launch()
    play(hwnd, 3)
    finish(hwnd)

if __name__ == "__main__":
    try:
        main()
    except (TimeoutError, RuntimeError,
            gui.FailSafeException) as error:
        print("停止しました", error)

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
