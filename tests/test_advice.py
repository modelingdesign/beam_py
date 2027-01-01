"""答えの求め方、判定、直し方が、安全率の計算と合っているかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import math                                                 # 数値の比較に使う
import pytest                                               # テスト用のライブラリ
import tawami                                               # 調べるプログラム
from tawami import unknown1, unknown2, unknown3             # 知りたい値に書く変数
from tawami.screen import advice                            # 判定と直し方

# 解説の1.4節の計算例（ABS樹脂の片持ち梁を、2 [mm] たわませて100万回押す）を、advice.py に渡す辞書の形で書いたもの
EXAMPLE = {
    "section": tawami.rectangle, "size_names": ["w", "h"], "w": 5, "h": 0.7,
    "support": tawami.fixed_free, "E": 2300, "l": 15, "delta": 2, "F": unknown1,
    "sigma_B": 45, "fatigue": tawami.fatigue_one_way, "a": 1.9, "b": 0.15, "N": 1e6,
}


def is_close(actual, expected):
    """2つの数値が、0.1 [%] 以内で一致しているか"""
    return math.isclose(actual, expected, rel_tol=1e-3)


def judge_heading(design, target_S, target_S_f):
    """design を計算して、判定の見出しだけを返す"""
    table = advice.calculate_design(design, S=unknown2, S_f=unknown3)
    color, heading, explanation = advice.judge(design, table, target_S, target_S_f)
    return heading


def test_judge():
    """2つの安全率に合わせて、判定が変わるか（計算例の安全率は、S が約2.1、S_f が約0.81）"""
    assert judge_heading(EXAMPLE, 2, 1.5) == "× 壊れます"                                         # S_f が 1 未満
    assert judge_heading({**EXAMPLE, "delta": 5}, 2, 1.5) == "× 壊れます"                         # S も 1 未満
    assert judge_heading({**EXAMPLE, "delta": 1.5}, 3, 1.5) == "△ 曲がったまま、戻らないおそれがあります"    # S が目標の 3 未満
    assert judge_heading({**EXAMPLE, "delta": 1.5}, 2, 1.5) == "△ 余裕が足りません"               # S は目標以上で、S_f だけが目標の 1.5 未満
    assert judge_heading({**EXAMPLE, "delta": 1}, 2, 1.5) == "○ 壊れません"                       # どちらも目標以上


def test_breaking_count():
    """壊れるまでの回数が、解説の5.7節の式で計算した値（約17万回）と合うか。少なすぎる回数は、数字で出さないか"""
    table = advice.calculate_design(EXAMPLE, S=unknown2, S_f=unknown3)
    assert "約17万回" in advice.judge(EXAMPLE, table, 2, 1.5)[2]
    weak_design = {**EXAMPLE, "delta": 4}                                                           # S は 1 より少し大きいが、すぐに疲労で壊れる
    weak_table = advice.calculate_design(weak_design, S=unknown2, S_f=unknown3)
    assert "1000回もくり返さないうちに" in advice.judge(weak_design, weak_table, 2, 1.5)[2]


def test_limits_of_example():
    """直し方の値が、解説の1.4節の値（高さは 0.3777 [mm]）を、安全な方へ丸めたものになるか"""
    table = advice.calculate_design(EXAMPLE, S=unknown2, S_f=unknown3)
    limits = advice.find_limits(EXAMPLE, table, target_S=2, target_S_f=1.5)
    assert [limit[:3] for limit in limits] == [["l", 20.5, "以上"], ["h", 0.377, "以下"], ["delta", 1.07, "以下"]]


def test_one_unknown():
    """知りたい値が1つのとき：その値と、2つの安全率が求まるか"""
    design, table = advice.solve_design(EXAMPLE, ["F", "S", "S_f"], target_S=2, target_S_f=1.5)
    assert is_close(table.loc["F", "値"], 0.5844) and is_close(table.loc["S", "値"], 2.096)         # 解説の1.4節の、1つ目の例
    # ボタンの設計例の2節：高さを 1.0 [mm] に決めてから、力が 1 [N] になる幅を求める
    button = {**EXAMPLE, "l": 15, "delta": 0.7, "F": 1, "h": 1.0}
    design, table = advice.solve_design(button, ["w", "S", "S_f"], target_S=2, target_S_f=1.5)
    assert is_close(table.loc["w", "値"], 8.385)


def test_two_unknowns():
    """知りたい値が2つのとき：厳しい方の安全率が、ちょうど目標になる値が求まるか"""
    design, table = advice.solve_design(EXAMPLE, ["F", "h", "S", "S_f"], target_S=2, target_S_f=1.5)
    assert is_close(table.loc["h", "値"], 0.3777) and is_close(table.loc["F", "値"], 0.09177)       # 解説の1.4節の、2つ目の例
    assert design["h"] == table.loc["h", "値"] and design["F"] == unknown1                          # 求めた高さが、数値で書き込まれている
    design, table = advice.solve_design(EXAMPLE, ["F", "h", "S", "S_f"], target_S=6, target_S_f=1.5)            # S の目標を大きくすると、S の方が厳しくなる
    assert table.loc["S", "値"] == 6 and table.loc["S_f", "値"] > 1.5
    design, table = advice.solve_design(EXAMPLE, ["F", "N", "S", "S_f"], target_S=6, target_S_f=1)              # 回数を求めるときは、いつも S_f の目標に合わせる
    assert is_close(table.loc["N", "値"], 1.657e5)                                                  # example.py の使い方2と同じ、壊れるまでの回数
    button = {**EXAMPLE, "l": 15, "delta": 0.7, "F": 1}
    design, table = advice.solve_design(button, ["w", "h", "S", "S_f"], target_S=2, target_S_f=1.5)             # 幅と高さを、同時に求める
    assert is_close(table.loc["h", "値"], 1.079) and is_close(table.loc["w", "値"], 6.674)


def test_typed_factors():
    """安全率を数字で決めると、ちょうどその安全率になる値が求まるか。決めなかった方の安全率は、計算されるか"""
    for S in [1.5, 3]:
        height = 2*(45/S)*15**2/(3*2300*2)                                                          # 片持ち梁の応力の式を、高さ h について解いたもの（ボタンの設計例の4節）
        design, table = advice.solve_design({**EXAMPLE, "S": S}, ["F", "h", "S_f"], target_S=2, target_S_f=1.5)
        assert table.loc["S", "値"] == S and is_close(table.loc["h", "値"], height)
        assert design["h"] == table.loc["h", "値"] and design["F"] == unknown1                      # 求めた高さが、数値で書き込まれている
    design, table = advice.solve_design({**EXAMPLE, "S_f": 1.5}, ["F", "h", "S"], target_S=2, target_S_f=1.5)
    assert is_close(table.loc["h", "値"], 0.3777) and is_close(table.loc["S", "値"], 3.886)         # 解説の1.4節の、2つ目の例
    design, table = advice.solve_design({**EXAMPLE, "S": 3, "S_f": 1}, ["F", "h", "N"], target_S=2, target_S_f=1.5)    # 2つとも決めて、回数も求める
    assert is_close(table.loc["N", "値"]**0.15, 1.9*(2*3 - 1))                                      # 解説の5.7節の、片振りの式（N^b = a(2S - 1)）


def test_impossible_unknowns():
    """決められない組み合わせは、間違った答えを出さずに、止まるか"""
    for unknown_names in [["N", "S", "S_f"], ["sigma_B", "S", "S_f"], ["F", "w", "S", "S_f"]]:      # 例：たわみが決まっていると、幅と力は、1組に決まらない
        with pytest.raises(ValueError):
            advice.solve_design({**EXAMPLE, "F": 1}, unknown_names, target_S=2, target_S_f=1.5)
    with pytest.raises(ValueError, match="けた"):                                                   # けたの多すぎる数字でも、画面に出せる文で止まる
        advice.solve_design({**EXAMPLE, "h": 1e300}, ["F", "S", "S_f"], target_S=2, target_S_f=1.5)


def test_cautions():
    """計算と実物の差が大きくなる条件に当てはまるときだけ、注意が出るか"""
    def caution_count(changes):
        """計算例の値を changes のように変えて計算し、注意の数を返す"""
        design = {**EXAMPLE, **changes}
        return len(advice.find_cautions(design, advice.calculate_design(design, S=unknown2, S_f=unknown3)))
    assert caution_count({"delta": 1.4}) == 0                                                       # たわみは、長さ 15 [mm] の1/10まで
    assert caution_count({"delta": 1.6}) == 1
    assert caution_count({"delta": 0.3, "support": tawami.fixed_fixed}) == 0                        # 両端固定梁では、高さ 0.7 [mm] の半分まで
    assert caution_count({"delta": 0.4, "support": tawami.fixed_fixed}) == 1
    assert caution_count({"delta": 0.5, "l": 6}) == 1                                               # 長さは、高さの10倍（7 [mm]）以上
    assert caution_count({"delta": 1, "N": 1e7}) == 1                                               # 回数は、1万回から100万回


def test_all_limits_meet_targets():
    """断面、支え方、力のかけ方、知りたい値を変えても、直し方の値で計算すれば、2つの安全率が目標以上になるか"""
    sections = [
        [tawami.rectangle, {"w": 5, "h": 0.7}],
        [tawami.hollow_rectangle, {"w": 5, "h": 2, "w_in": 3, "h_in": 1}],
        [tawami.circle, {"d": 1.5}],
        [tawami.hollow_circle, {"d": 2, "d_in": 1}],
        [tawami.t_shape, {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.8}],
    ]
    # [支え方の関数, 疲労の関数, 先に決まっている値と、知りたい値, S の目標]（S の目標が 6 のときは、疲労破壊より、一発破壊の目標で寸法が決まる）
    conditions = [
        [tawami.fixed_free, tawami.fatigue_one_way, {"delta": 2, "F": unknown1}, 2],
        [tawami.supported_supported, tawami.fatigue_two_way, {"delta": 2, "F": unknown1}, 6],
        [tawami.fixed_fixed, tawami.fatigue_one_way, {"delta": unknown1, "F": 100}, 6],
        [tawami.fixed_free, tawami.fatigue_two_way, {"delta": 2, "F": 1, "E": unknown1}, 2],
        [tawami.supported_supported_distributed, tawami.fatigue_one_way, {"delta": unknown1, "F": 10}, 2],
    ]
    for section, sizes in sections:
        for support, fatigue, load, target_S in conditions:
            design = {**EXAMPLE, "section": section, "size_names": list(sizes), **sizes, "support": support, "fatigue": fatigue, **load}
            table = advice.calculate_design(design, S=unknown2, S_f=unknown3)
            limits = advice.find_limits(design, table, target_S, target_S_f=1.5)
            assert len(limits) >= 2                                                                 # 長さと、決まっている値は、どの条件でも直し方がある
            for variable_name, limit, direction, table in limits:
                assert table.loc[variable_name, "値"] == limit                                      # 丸めた値で、計算し直しているか
                assert table.loc["S", "値"] >= target_S and table.loc["S_f", "値"] >= 1.5
                assert table.loc["S", "値"] < 1.05*target_S or table.loc["S_f", "値"] < 1.05*1.5    # どちらかの目標に、ほぼちょうどか（余分に厳しくしていないか）


def test_limits_of_solved_design():
    """高さを求めた後は、欄に入れた値が、ちょうど限界になる。その値が、計算の端数のせいで、1つ隣の数字にならないか"""
    for section, sizes in [[tawami.rectangle, {"w": 3.4, "h": 0.9}], [tawami.t_shape, {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.8}]]:
        design = {**EXAMPLE, "section": section, "size_names": list(sizes), **sizes, "delta": 0.7}
        solved_design, table = advice.solve_design(design, ["F", "h", "S", "S_f"], target_S=2, target_S_f=1.5)
        limits = {variable_name: limit for variable_name, limit, direction, limit_table in advice.find_limits(solved_design, table, target_S=2, target_S_f=1.5)}
        assert limits["l"] == 15 and limits["delta"] == 0.7
        assert 0.99*table.loc["h", "値"] < limits["h"] < table.loc["h", "値"]                       # 求めた高さは、目標を下回らないように、小さい方に丸める


def test_round_safely():
    """「以上」は切り上げ、「以下」は切り捨てて、有効数字3桁になるか"""
    assert advice.round_safely(20.42, "以上") == 20.5
    assert advice.round_safely(0.3777, "以下") == 0.377
    assert advice.round_safely(12345, "以上") == 12400


def test_factor_text():
    """画面に出す安全率が、切り捨てになるか。もともと3桁の数字は、そのまま出るか"""
    assert advice.factor_text(1.996) == "1.99"
    assert advice.factor_text(2.07) == "2.07" and advice.factor_text(2) == "2"


def test_check_sizes():
    """穴や板の厚みが大きすぎるときだけ、直し方の文を出して止まるか"""
    advice.check_sizes(tawami.rectangle, {"w": 5, "h": 0.7})
    advice.check_sizes(tawami.hollow_circle, {"d": 2, "d_in": 1})
    advice.check_sizes(tawami.hollow_circle, {"d_in": 3})                                           # 断面の直径が、まだ決まっていないとき
    with pytest.raises(ValueError, match="直径"):                                                   # match：エラーの文に、この言葉が入っているか
        advice.check_sizes(tawami.hollow_circle, {"d": 2, "d_in": 2})
    with pytest.raises(ValueError, match="高さ"):
        advice.check_sizes(tawami.hollow_rectangle, {"w": 5, "h": 2, "w_in": 3, "h_in": 2.5})
    plates = {"w": 5, "h": 2, "t_f": 1.2, "t_w": 1}
    advice.check_sizes(tawami.t_shape, plates)                                                      # 横の板が1枚なら、高さに収まる
    with pytest.raises(ValueError, match="横の板（2枚）"):                                          # 2枚だと、合計が高さを超える
        advice.check_sizes(tawami.i_shape, plates)
    with pytest.raises(ValueError, match="縦の板（2枚）"):
        advice.check_sizes(tawami.inverted_u_shape, {**plates, "t_w": 2.5})


def test_dimension_range():
    """グラフに使う表が、今の値と、目標を満たす限界の値の、両方を含む範囲で計算されるか"""
    table = advice.calculate_design(EXAMPLE, S=unknown2, S_f=unknown3)
    limits = advice.find_limits(EXAMPLE, table, target_S=2, target_S_f=1.5)
    heights = [table.loc["h", "値"] for table in advice.calculate_dimension_range(EXAMPLE, "h", limits)]
    assert min(heights) < 0.377 and max(heights) > 0.7
    hollow = {**EXAMPLE, "section": tawami.hollow_circle, "size_names": ["d", "d_in"], "d": 2, "d_in": 1.9}
    for table in advice.calculate_dimension_range(hollow, "d", []):                                 # 穴より小さい断面は、計算しない
        assert table.loc["d", "値"] > 1.9
