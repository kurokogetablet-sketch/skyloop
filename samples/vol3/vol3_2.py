import ctypes
from ctypes import wintypes as w
import time

user = ctypes.WinDLL("user32")
find = user.FindWindowW
find.argtypes = [w.LPCWSTR, w.LPCWSTR]
find.restype = w.HWND
TITLE = "練習用ゲーム"

print("今からゲームを起動してください")
for _ in range(30):
    hwnd = find(None, TITLE)
    if hwnd:
        print("見つけました", hwnd)
        break
    time.sleep(1)
else:
    print("見つかりませんでした")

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
