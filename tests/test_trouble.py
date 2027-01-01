"""計算できないときの案内が、正しい理由と、本当に計算できる組み合わせを出すかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import pytest                                               # テスト用のライブラリ
import tawami                                               # 断面、支え方、疲労の関数
from tawami.screen import advice, trouble                   # 答えの求め方と、計算できないときの案内

# 画面を開いたときに入っている値（ABS樹脂の片持ち梁）。全部の変数に、数値を入れておく
FIRST_DESIGN = {
    "section": tawami.rectangle, "size_names": ["w", "h"], "w": 3.4, "h": 0.9,
    "support": tawami.fixed_free, "E": 2300, "l": 10, "delta": 0.7, "F": 1,
    "sigma_B": 45, "fatigue": tawami.fatigue_one_way, "a": 1.9, "b": 0.15, "N": 1e6, "S": 2, "S_f": 1.5,
}
BOX_DESIGN = {**FIRST_DESIGN, "section": tawami.hollow_rectangle, "size_names": ["w", "h", "w_in", "h_in"], "w": 5, "h": 2, "w_in": 3, "h_in": 1}
T_DESIGN = {**FIRST_DESIGN, "section": tawami.t_shape, "size_names": ["w", "h", "t_f", "t_w"], "w": 6, "h": 2, "t_f": 0.8, "t_w": 0.8}


@pytest.mark.parametrize("design, unknown_names, words", [  # 下のテストを、組み合わせの数だけくり返す
    [FIRST_DESIGN, ["N", "S", "S_f"], ["両方に数字", "0.9976 [N]", "「求める」を付けて"]],              # 力とたわみの両方に、数字が入っている
    [T_DESIGN, ["t_w", "S", "S_f"], ["縦の板の厚み", "より小さくなりません", "1 [N]"]],                 # どんなに薄くしても、力が 1 [N] まで下がらない
    [FIRST_DESIGN, ["F", "w", "S", "S_f"], ["断面の幅", "S が 2.07、S_f が 0.799 にしかならず"]],       # 幅を変えても、安全率が変わらない
    [T_DESIGN, ["F", "h", "S", "S_f"], ["断面の高さ", "まで変えても", "届きません"]],                   # どんなに薄くしても、目標に届かない
    # 安全率を、数字で決めたとき
    [FIRST_DESIGN, ["F", "w", "S_f"], ["断面の幅", "安全率 S は 2.07 で、欄に入れた 2 になりません"]],
    [FIRST_DESIGN, ["F", "N", "S_f"], ["繰り返し回数", "1万回 から 1億回", "欄に入れた 2 になりません"]],         # 回数を変えても、S は変わらない
    [FIRST_DESIGN, ["F", "h", "l"], ["S が 2 のとき、S_f は 0.772", "「繰り返し回数」か"]],  # 回数が決まっていると、S と S_f の比は変わらない
    [BOX_DESIGN, ["delta", "w_in", "S", "S_f"], ["いつも目標以上", "「求める」を外して"]],              # どんな値でも、目標を満たす
])
def test_reasons_and_alternatives(design, unknown_names, words):
    """計算できない理由に、大事な言葉と数字が入っているか。代わりの組み合わせは、本当に計算できて、目標を満たすか"""
    with pytest.raises(ValueError):                         # この組み合わせでは、計算できない
        advice.solve_design(design, unknown_names, target_S=2, target_S_f=1.5)
    reason = trouble.explain_trouble(design, unknown_names, target_S=2, target_S_f=1.5)
    for word in words:
        assert word in reason
    alternatives = trouble.find_alternatives(design, unknown_names, target_S=2, target_S_f=1.5)
    assert 1 <= len(alternatives) <= 3
    for removed_name, added_name, table in alternatives:
        assert removed_name in unknown_names and added_name not in unknown_names
        if len(unknown_names) == 4:                         # 安全率のほかに2つ求めるときは、厳しい方の安全率が、ちょうど目標になる値が求まる
            assert table.loc["S", "値"] >= 1.999 and table.loc["S_f", "値"] >= 1.499


def test_range_text():
    """安全率の範囲を、読みやすい文字にできるか"""
    assert trouble.range_text([0.5, 1.2, 0.8]) == "0.5 から 1.2"
    assert trouble.range_text([2.07, 2.07]) == "2.07"
