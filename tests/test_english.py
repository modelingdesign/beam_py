"""英語の画面に、日本語が残っていないかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
失敗したときは、表示された日本語の文と、その英語を、tawami/screen/english.py の対訳表に足す。
"""
import ast                                                  # プログラムを部品に分けて、書いてある文を取り出すために使う
import re                                                   # 文字に日本語が入っているかを調べるために使う
import runpy                                                # 画面のファイルを、最初から読み込み直すために使う
from pathlib import Path                                    # ファイルを読むために使う
import marimo                                               # 画面を作るライブラリ
import pytest                                               # テスト用のライブラリ
import tawami                                               # 調べるプログラム
from tawami.screen import english                           # 英語の対訳表

PROGRAM_FOLDER = Path(tawami.__file__).parent               # tawami フォルダの場所
JAPANESE = re.compile("[ぁ-んァ-ヶ一-龠、。「」（）：]")     # 日本語だけで使う文字（[ ] の中の、どれか1文字に合う）


def texts_in_program(file_name):
    """プログラムに書いてある日本語の文を、1行ずつ取り出す（# の後ろのコメントと、ファイルや関数の説明は除く）"""
    parts = list(ast.walk(ast.parse((PROGRAM_FOLDER/file_name).read_text(encoding="utf-8"))))    # プログラムを部品に分けて、並べる
    skipped_parts = []                                      # 取り出さない部品
    texts = []
    for part in parts:
        if isinstance(part, ast.Expr):                      # 値をどこにも入れていない文：ファイルや関数の説明
            skipped_parts.append(part.value)
        if isinstance(part, ast.JoinedStr):                 # f"…"：値が入る { } の所を 1 に替えて、1つの文につなぐ
            texts.append("".join(piece.value if isinstance(piece, ast.Constant) else "1" for piece in part.values))
            skipped_parts.extend(part.values)               # つないだので、ばらばらの文は取り出さない
    for part in parts:
        if isinstance(part, ast.Constant) and isinstance(part.value, str) and part not in skipped_parts:    # ふつうの "…"
            texts.append(part.value)
    lines = re.split(r"\n\s*|<br>", "\n".join(texts))       # 対訳表と同じように、改行と <br> で分ける
    return [line for line in lines if JAPANESE.search(line)]


@pytest.mark.parametrize("file_name", [                     # 下のテストを、ファイルの数だけくり返す
    "screen/app.py", "screen/formulas.py", "screen/pictures.py", "solver.py", "advice.py", "trouble.py", "texts.py", "materials.py", "variables.py", "plots.py",
])
def test_all_texts_have_english(file_name):
    """画面に出す文が、全部、対訳表で英語に直せるか"""
    missing_texts = []                                      # 英語に直せなかった文
    for line in texts_in_program(file_name):
        if JAPANESE.search(english.to_english(line)) and not line.startswith("tawami｜"):    # tawami｜…：ブラウザのタブに出る題名（日本語のまま）
            missing_texts.append(line)
    assert missing_texts == []


def test_english_screen(monkeypatch):
    """英語の画面が、エラーを出さずに動き、日本語が残らないか"""
    monkeypatch.setattr(marimo, "running_in_notebook", lambda: True)            # 「?lang=en」を付けて開いたのと同じ状態にする
    monkeypatch.setattr(marimo, "query_params", lambda: {"lang": "en"})
    english_screen = runpy.run_path(str(PROGRAM_FOLDER/"screen/app.py"))["app"]
    outputs, variables = english_screen.run()
    screen_text = "".join(output.text for output in outputs if output is not None)
    assert "Will break" in screen_text
    assert set(JAPANESE.findall(screen_text)) <= set("日本語")                  # 残ってよいのは、「日本語」の画面へのリンクだけ（<=：左の集まりが、右の集まりに全部入っている）


def test_numbers_in_english():
    """回数のけたが、英語の書き方に直るか。数値の入った文が、正しい順番で英語になるか"""
    assert english.to_english("100万回") == "1,000,000 cycles"
    assert english.to_english("1.5億回") == "150,000,000 cycles"
    assert english.to_english("約17万回くり返すと、疲労で壊れる計算です。100万回まで、もちません。") == (
        "The calculation shows that it breaks by fatigue after about 170,000 cycles. It does not last 1,000,000 cycles."
    )
