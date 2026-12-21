# SkyLoop　夕映えの浮島

『Pythonによる画面操作自動化入門』第１〜３巻の練習用ゲームです。
RPG版では、画面左下のコマンドを押すと戦闘やイベントが進みます。

[教材配布ページ](https://kurokogetablet-sketch.github.io/skyloop/) ｜ [リリース一覧](https://github.com/kurokogetablet-sketch/skyloop/releases)

## 読者の方へ

Windows 11、Python 3.9 以降（Tkinter 付き）を想定しています。
RPG版の配布ファイルは **SkyLoop-RPG-vol3-MIT.zip** です。
GitHub が自動生成する Source code の ZIP とはフォルダーの配置が違います。

1. ZIPをすべて展開し、SkyLoop-RPG フォルダーを開きます。旧版の画像を混ぜないでください。
2. start.bat を実行して約３秒待ちます。初期状態は F2 です。
3. 「戦闘開始」を押し、約４秒後に「戦闘結果」を押すと勝利数が１増えます。

| モード | 練習内容 |
|---|---|
| F1 基本 | 画像を見つけてクリックし、結果を待つ |
| F2 周回 | レベルアップやイベントに対応しながら繰り返す |
| F3 起動・終了 | デスクトップから起動し、指定回数だけ戦って終了する |

ゲーム単体に追加ライブラリは不要です。自動操作の準備は [START-HERE.txt](game/START-HERE.txt) と [README.txt](game/README.txt) を参照してください。
第３巻では「Sky Loop RPG」のショートカットを作り、名前も含めて各自の環境で shortcut.png を用意します。
自動操作を実行する前に配布ページや画像のプレビューを閉じてください。

## 開発と配布

リポジトリのルートで実行します。

```powershell
python game/game.py
python scripts/build_release.py --check
python scripts/build_release.py
python tests/test_release.py
```

ゲームの終了後にビルドしてください。生成先は dist/SkyLoop-RPG-vol3-MIT.zip です。
配布時には game/ の素材と samples/vol3/ の７本を同じ SkyLoop-RPG/ 以下にまとめます。
読者と同じ条件で試すときは生成したZIPを別の場所に展開してください。
tests/test_release.py は一時フォルダーで配布物を組み立て、同梱のゲームテストも実行します。
GUIの起動や実際のマウス操作は行いません。

- game/ にゲーム、素材、説明書があります。新しい素材を追加したら scripts/build_release.py の対象一覧も更新してください。
- docs/index.html は GitHub Pages 用の単体HTMLです。RPG版のリンク先は v1.1.0 です。
- 公開時は先にリリースへ配布ZIPを添付し、取得できることを確認してからページを切り替えます。
- dist/、個人環境の shortcut.png、同人誌原稿はコミットしません。

## ライセンス

[MIT License](LICENSE) © 2026 SkyLoop contributors

教材のゲーム・素材・コードには MIT ライセンスを適用します。同人誌の本文・解説図は対象外です。
