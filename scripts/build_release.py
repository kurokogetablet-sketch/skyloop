"""SkyLoop RPG版 第3巻用。scripts/build_release.py に置き、Python 3.9 以降で実行。"""
import argparse
import hashlib
from pathlib import Path
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "dist" / "SkyLoop-RPG-vol3-MIT.zip"

# ZIP 内の SkyLoop-RPG/ からの相対パス → リポジトリ内の候補（左から優先）。
# 個人の shortcut.png や .env などを入れないため、対象を明示する。
GAME_FILES = (
    "game.py", "check_screen.py", "shortcut.py", "start.bat",
    "art/bot.png", "art/sky.ico", "art/sky.png", "art/sprout.png",
    "art/blade.png", "art/chest.png", "art/heart.png", "art/logo.png",
    "art/hit.wav", "art/select.wav", "art/victory.wav",
    "battle_start.png", "button.png", "close.png", "event.png",
    "home.png", "levelup.png", "missing_button.png", "result.png", "screen.png",
)
SOURCES = {name: ("game/" + name,) for name in GAME_FILES}
SOURCES.update({
    "LICENSE": ("LICENSE", "game/LICENSE"),
    "README.txt": ("game/README.txt", "README.txt"),
    "START-HERE.txt": ("game/START-HERE.txt", "START-HERE.txt", "samples/vol3/START-HERE.txt"),
    "test_game.py": ("tests/test_game.py", "game/test_game.py"),
})
for chapter in range(1, 8):
    filename = f"vol3_{chapter}.py"
    SOURCES[filename] = ("samples/vol3/" + filename,)


def read_sources():
    contents = {}
    errors = []
    for name, candidates in sorted(SOURCES.items()):
        path = next((ROOT / src for src in candidates if (ROOT / src).is_file()), None)
        if path is None:
            errors.append("不足: " + " または ".join(candidates))
            continue
        if path.resolve() != path:
            errors.append(f"リンクは使用できません: {path}")
            continue
        data = path.read_bytes()
        if not data:
            errors.append(f"空のファイル: {path}")
            continue
        if name.endswith(".py"):
            # コンパイルのみ。自動操作プログラムは実行しない。
            compile(data, str(path), "exec")
        if name == "LICENSE" and not all(x in data for x in (
                b"Permission is hereby granted", b"SkyLoop contributors",
                b'THE SOFTWARE IS PROVIDED "AS IS"')):
            errors.append("LICENSE の MIT 許諾文・著作権表示・免責条項を確認してください。")
        if name.endswith((".bat", ".txt", ".py")) or name == "LICENSE":
            data = data.replace(b"\r\n", b"\n")
            if name.endswith((".bat", ".txt")):
                data = data.replace(b"\n", b"\r\n")
        if name.endswith(".png") and not data.startswith(b"\x89PNG\r\n\x1a\n"):
            errors.append(f"PNG形式を確認してください: {path}")
        if name.endswith(".wav") and (data[:4] != b"RIFF" or data[8:12] != b"WAVE"):
            errors.append(f"WAV形式を確認してください: {path}")
        contents["SkyLoop-RPG/" + name] = data
    for first, second in (("button.png", "battle_start.png"), ("screen.png", "result.png")):
        if contents.get("SkyLoop-RPG/" + first) != contents.get("SkyLoop-RPG/" + second):
            errors.append(f"第１巻の画像と一致しません: {first} / {second}")
    if errors:
        raise ValueError("\n".join(errors))
    return contents


def verify(path, contents):
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if sorted(names) != sorted(contents):
            raise ValueError("ZIP のファイル構成が一致しません。")
        for name, expected in contents.items():
            if archive.read(name) != expected:
                raise ValueError(f"ZIP 内の内容が一致しません: {name}")


def build(contents):
    directory = OUTPUT.parent
    if directory.resolve() != directory:
        raise ValueError("dist にはリンクではなく通常のフォルダーを使ってください。")
    directory.mkdir(exist_ok=True)
    # 作成・照合に成功した場合だけ、以前の配布物と置き換える。
    with tempfile.TemporaryDirectory(dir=str(directory)) as work:
        temp = Path(work) / OUTPUT.name
        with zipfile.ZipFile(temp, "w") as archive:
            for name, data in contents.items():
                # 更新時刻と権限を固定。入力が同じなら同一環境で再現可能。
                info = zipfile.ZipInfo(name, (2026, 12, 21, 23, 46, 40))
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
        verify(temp, contents)
        temp.replace(OUTPUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="ZIP を作成せず、入力ファイルを検査")
    args = parser.parse_args()
    try:
        contents = read_sources()
        print(f"入力確認 OK: {len(contents)} ファイル")
        if not args.check:
            build(contents)
            print("作成・照合 OK:", OUTPUT)
            print("SHA-256:", hashlib.sha256(OUTPUT.read_bytes()).hexdigest())
    except (OSError, SyntaxError, ValueError, zipfile.BadZipFile) as error:
        parser.exit(1, f"ビルド失敗: {error}\n")


if __name__ == "__main__":
    main()
