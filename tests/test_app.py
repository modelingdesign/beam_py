"""操作画面が、エラーを出さずに動くかを確かめるテスト（ブラウザは開かない）

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import pytest                                               # テスト用のライブラリ
import tawami                                               # 断面、支え方、疲労の関数
from tawami import unknown1, unknown2, unknown3             # 知りたい値に書く変数
from tawami.materials import MATERIALS                      # 材料の代表値
from tawami.screen import advice, app                       # 判定と、調べる画面（app はファイル、app.app は、その中の画面を指す）


def test_first_screen():
    """開いたときの値（解説の8.3節の例）で、画面の全部のセルが動き、「壊れます」の判定になるか"""
    outputs, variables = app.app.run()                      # 画面に出すものと、セルで作った変数が返る
    assert variables["color"] == "danger"
    assert len(variables["limits"]) == 3                    # 直し方は、長さ、高さ、たわみ量の3つ


def test_all_choices():
    """画面で選べる、断面、支え方、押し方のどれを選んでも、最初に入っている値で計算できるか"""
    material = MATERIALS["ABS樹脂"]
    for section, sizes in app.SECTIONS.values():
        for support, no_inputs in app.SUPPORTS.values():
            for solved_name, load in app.LOADS.values():
                design = {
                    "section": section, "sizes": sizes, "support": support, "l": 15, solved_name: unknown1, **load,    # 「**」：辞書の中身を、ここに足す
                    "E": material["E"], "sigma_B": material["sigma_B"], "fatigue": tawami.fatigue_one_way, "a": 1.9, "b": 0.15, "N": 1e6,
                }
                assert advice.size_problem(sizes) == ""
                assert advice.calculate_design(design, S=unknown2, S_f=unknown3).loc["S", "値"] > 0


def test_read_number():
    """欄に打った文字を、数値に直せるか（全角の数字も読めるか）"""
    assert app.read_number("0.7", "断面の高さ") == 0.7
    assert app.read_number("０．７", "断面の高さ") == 0.7
    assert app.read_number(" 15 ", "梁の長さ") == 15


def test_wrong_number():
    """数字でないものや、0 以下の数字が打たれたら、どの欄を直せばよいかを書いて止まるか"""
    for text in ["", "abc", "0.7mm", "0", "-1"]:
        with pytest.raises(ValueError, match="断面の高さ"):  # この中で、「断面の高さ」という言葉の入った ValueError が起きれば、テストは成功になる
            app.read_number(text, "断面の高さ")
