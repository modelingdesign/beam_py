"""操作画面が、エラーを出さずに動くかを確かめるテスト（ブラウザは開かない）

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import marimo                                               # 画面を作るライブラリ
import pytest                                               # テスト用のライブラリ
import tawami                                               # 断面、支え方、応力、疲労の関数
from tawami import unknown1, unknown2, unknown3             # 知りたい値に書く変数
from tawami.materials import MATERIALS                      # 材料の代表値
from tawami.screen import app                               # 調べる画面（app はファイル、app.app は、その中の画面を指す）


def test_first_screen():
    """開いたときの値（ボタンの設計例の2節）で、画面の全部のセルが動き、「壊れます」の判定になるか"""
    outputs, variables = app.app.run()                      # 画面に出すものと、セルで作った変数が返る
    assert variables["color"] == "danger"
    assert variables["unknown_names"] == ["F", "S", "S_f"]  # 最初は、押す力と、2つの安全率に「求める」のチェックが付いている
    assert len(variables["limits"]) == 3                    # 直し方は、長さ、高さ、たわみの3つ


def test_all_choices():
    """画面で選べる、断面と支え方のどれを選んでも、最初に入っている値で、力もたわみも求められるか"""
    material = MATERIALS["ABS樹脂"]
    for section, sizes in app.SECTIONS.values():
        for support in app.SUPPORTS.values():
            for unknown_name in ["F", "delta"]:
                loads = {"l": app.LOADS["l"], "delta": app.LOADS["delta"], "F": app.LOADS["F"], unknown_name: unknown1}    # 力かたわみの、どちらかを求める
                table, answer_names = tawami.calculate_beam(                                         # 穴や板の厚みが大きすぎれば、ここで止まって失敗になる
                    section(**sizes),                       # 「**」：辞書の中身を、w=3.4, h=0.9 の形に直して渡す
                    support(E=material["E"], **loads),
                    tawami.bending_stress(sigma_B=material["sigma_B"], S=unknown2),
                    tawami.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown3),
                )
                assert table.loc["S", "値"] > 0


def test_checked_names():
    """「求める」にチェックが付いた値だけを、決まった順番で返すか。選んでいない断面の寸法は、含めないか"""
    rectangle_button, circle_button = list(app.SECTIONS)[0], list(app.SECTIONS)[2]
    checks = {variable_name: marimo.ui.checkbox(value=(variable_name in ["h", "F"])) for variable_name in app.UNKNOWN_ORDER}
    assert app.checked_names(checks, rectangle_button) == ["F", "h"]
    assert app.checked_names(checks, circle_button) == ["F"]                                         # 円形には、高さ h が無い


def test_unknown_count():
    """「求める」の数が合うときは、そのまま進み、合わないときは、直し方を書いて止まるか"""
    for unknown_names in [["F", "S", "S_f"], ["F", "h", "S", "S_f"], ["F", "h", "S"], ["F", "h", "S_f"], ["F", "h", "N"]]:    # 安全率に数字を入れた分だけ、ほかの値を求められる
        app.check_unknown_count(unknown_names)
    for unknown_names, words in [
        [["S", "S_f"], "1つも付いていません"],
        [["F", "h", "l", "S", "S_f"], "2つまでです。いま、「押す力」、「断面の高さ」、「梁の長さ」に付いています"],    # どれに付いているかも、書いてあるか
        [["F", "S"], "あと1つ、「求める」を付けてください"],
        [["F"], "あと2つ、「求める」を付けてください"],
        [["F", "h", "l", "S"], "多すぎます。いま、安全率のほかに、「押す力」、「断面の高さ」、「梁の長さ」に付いています"],
    ]:
        with pytest.raises(ValueError, match=words):
            app.check_unknown_count(unknown_names)


def test_read_number():
    """欄に打った文字を、数値に直せるか（全角の数字も読めるか）"""
    assert app.read_number("0.7", "断面の高さ") == 0.7
    assert app.read_number("０．７", "断面の高さ") == 0.7
    assert app.read_number(" 15 ", "梁の長さ") == 15


def test_wrong_number():
    """数字でないものや、0 以下の数字が打たれたら、どの欄を直せばよいかを書いて止まるか"""
    for text in ["", "abc", "0.7mm", "0", "-1", "1e-9", "1e30", "nan"]:
        with pytest.raises(ValueError, match="断面の高さ"):  # この中で、「断面の高さ」という言葉の入った ValueError が起きれば、テストは成功になる
            app.read_number(text, "断面の高さ")
