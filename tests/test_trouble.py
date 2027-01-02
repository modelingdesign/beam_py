"""計算できないときに、正しい理由と、本当に計算できる組み合わせを出すかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import pytest                                               # テスト用のライブラリ
import tawami                                               # 断面、支え方、疲労の関数
from tawami import advice, trouble                          # 答えの求め方と、計算できない理由
from tawami import unknown1, unknown2, unknown3, unknown4   # 知りたい値に書く変数

TARGETS = {"S": 2, "S_f": 1.5}                              # 安全率の目標
# 画面を開いたときに入っている値（ABS樹脂の片持ち梁）。全部の変数に、数値を入れておく
FIRST_VALUES = {"w": 3.4, "h": 0.9, "l": 10, "delta": 0.7, "F": 1, "N": 1e6, "S": 2, "S_f": 1.5}
BOX_VALUES = {**FIRST_VALUES, "w": 5, "h": 2, "w_in": 3, "h_in": 1}
T_VALUES = {**FIRST_VALUES, "w": 6, "h": 2, "t_f": 0.8, "t_w": 0.8}


def make_parts(section, usual_values, unknown_names):
    """usual_values のうち、unknown_names の値だけを知りたい値に替えて、4つの関数を並べる"""
    values = {**usual_values, **dict(zip(unknown_names, [unknown1, unknown2, unknown3, unknown4]))}    # zip：2つのリストから、1つずつ取り出して組にする
    sizes = {name: value for name, value in values.items() if name in ["w", "h", "w_in", "h_in", "t_f", "t_w"]}
    return [
        section(**sizes),
        tawami.fixed_free(E=2300, l=values["l"], delta=values["delta"], F=values["F"]),
        tawami.bending_stress(sigma_B=45, S=values["S"]),
        tawami.fatigue_one_way(a=1.9, b=0.15, N=values["N"], S_f=values["S_f"]),
    ]


@pytest.mark.parametrize("section, usual_values, unknown_names, words", [  # 下のテストを、組み合わせの数だけくり返す
    [tawami.rectangle, FIRST_VALUES, ["N", "S", "S_f"], ["両方が数値で決まっています", "0.9976 [N]", "どちらかを求めて"]],              # 力とたわみの両方が、決まっている
    [tawami.t_shape, T_VALUES, ["t_w", "S", "S_f"], ["縦の板の厚み", "より小さくなりません", "1 [N]"]],                 # どんなに薄くしても、力が 1 [N] まで下がらない
    [tawami.rectangle, FIRST_VALUES, ["F", "w", "S", "S_f"], ["断面の幅", "S が 2.07、S_f が 0.799 にしかならず"]],     # 幅を変えても、安全率が変わらない
    [tawami.t_shape, T_VALUES, ["F", "h", "S", "S_f"], ["断面の高さ", "まで変えても", "届きません"]],                   # どんなに薄くしても、目標に届かない
    # 安全率を、数字で決めたとき
    [tawami.rectangle, FIRST_VALUES, ["F", "w", "S_f"], ["断面の幅", "安全率 S は 2.07 で、決めた 2 になりません"]],
    [tawami.rectangle, FIRST_VALUES, ["F", "N", "S_f"], ["繰り返し回数", "1万回 から 1億回", "決めた 2 になりません"]],    # 回数を変えても、S は変わらない
    [tawami.rectangle, FIRST_VALUES, ["F", "h", "l"], ["S が 2 のとき、S_f は 0.772", "繰り返し回数か"]],               # 回数が決まっていると、S と S_f の比は変わらない
    [tawami.hollow_rectangle, BOX_VALUES, ["delta", "w_in", "S", "S_f"], ["いつも目標以上", "好きな値に決めて"]],       # どんな値でも、目標を満たす
])
def test_reasons_and_alternatives(section, usual_values, unknown_names, words):
    """計算できない理由に、大事な言葉と数字が入っているか。代わりの組み合わせは、本当に計算できて、目標を満たすか"""
    parts = make_parts(section, usual_values, unknown_names)
    with pytest.raises(ValueError):                         # この組み合わせでは、計算できない
        advice.calculate_for_targets(parts, TARGETS)
    reason = trouble.explain_trouble(parts, TARGETS, usual_values)
    for word in words:
        assert word in reason
    alternatives = trouble.find_alternatives(parts, TARGETS, usual_values)
    assert 1 <= len(alternatives) <= 3
    for removed_name, added_name, table in alternatives:
        assert removed_name in unknown_names and added_name not in unknown_names
        if len(unknown_names) == 4:                         # 安全率のほかに2つ求めるときは、厳しい方の安全率が、ちょうど目標になる値が求まる
            assert table.loc["S", "値"] >= 1.999 and table.loc["S_f", "値"] >= 1.499


def test_reasons_without_usual_values():
    """だいたいの大きさを渡さなくても（solve_beam から使うとき）、理由が分かるか。理由を調べられないときは、空の文字を返すか"""
    parts = make_parts(tawami.rectangle, FIRST_VALUES, ["F", "w", "S", "S_f"])
    assert "S が 2.07、S_f が 0.799 にしかならず" in trouble.explain_trouble(parts, TARGETS, {})
    assert "安全率は、S が 2.07 にしかならず" in trouble.explain_trouble(parts[:3], {"S": 3, "S_f": 1.5}, {})    # 疲労の関数を並べないとき（[:3]：初めの3つ）
    assert trouble.explain_trouble(make_parts(tawami.rectangle, FIRST_VALUES, ["F"]), TARGETS, {}) == ""                # 知りたい値の数が、式の数と合わない
    assert trouble.explain_trouble(make_parts(tawami.rectangle, FIRST_VALUES, ["F", "h", "l", "S_f"]), TARGETS, {}) == ""    # 安全率を1つ決めたのに、知りたい値が多すぎる
    assert trouble.explain_trouble(make_parts(tawami.rectangle, FIRST_VALUES, ["F", "h"])[:2], TARGETS, {}) == ""       # 応力の関数を並べていないのに、知りたい値が多すぎる（[:2]：初めの2つ）
    assert trouble.explain_trouble(make_parts(tawami.hollow_rectangle, {**BOX_VALUES, "h_in": 3}, ["F", "S", "S_f"]), TARGETS, {}) == ""    # 穴が、断面より大きい
    small_box = {**BOX_VALUES, "w": 0.05, "h": 0.05, "h_in": 0.01}                                                      # 小さすぎて、穴の幅の、試せる値が無い
    assert trouble.explain_trouble(make_parts(tawami.hollow_rectangle, small_box, ["F", "w_in", "S", "S_f"]), TARGETS, {}) == "内側（穴）の幅をどう変えても、ほかの値に合いません。"


def test_range_text():
    """安全率の範囲を、読みやすい文字にできるか"""
    assert trouble.range_text([0.5, 1.2, 0.8]) == "0.5 から 1.2"
    assert trouble.range_text([2.07, 2.07]) == "2.07"
