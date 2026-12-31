"""判定と直し方が、安全率の計算と合っているかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import tawami                                               # 調べるプログラム
from tawami import unknown1, unknown2, unknown3             # 知りたい値に書く変数
from tawami.screen import advice                            # 判定と直し方

# 解説の1.4節の計算例（ABS樹脂の片持ち梁を、2 [mm] たわませて100万回押す）を、advice.py に渡す辞書の形で書いたもの
EXAMPLE = {
    "section": tawami.rectangle, "sizes": {"w": 5, "h": 0.7},
    "support": tawami.fixed_free, "l": 15, "delta": 2, "F": unknown1,
    "E": 2300, "sigma_B": 45, "fatigue": tawami.fatigue_one_way, "a": 1.9, "b": 0.15, "N": 1e6,
}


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
    limits = advice.find_limits(EXAMPLE, target_S=2, target_S_f=1.5)
    assert [limit[:3] for limit in limits] == [["l", 20.5, "以上"], ["h", 0.377, "以下"], ["delta", 1.07, "以下"]]


def test_all_limits_meet_targets():
    """断面、支え方、押し方、使い方を変えても、直し方の値で計算すれば、2つの安全率が目標以上になるか"""
    sections = [
        [tawami.rectangle, {"w": 5, "h": 0.7}],
        [tawami.hollow_rectangle, {"w": 5, "h": 2, "w_in": 3, "h_in": 1}],
        [tawami.circle, {"d": 1.5}],
        [tawami.hollow_circle, {"d": 2, "d_in": 1}],
    ]
    # [支え方の関数, 疲労の関数, 先に決まっている値, S の目標]（S の目標が 6 のときは、疲労破壊より、一発破壊の目標で寸法が決まる）
    conditions = [
        [tawami.fixed_free, tawami.fatigue_one_way, {"delta": 2, "F": unknown1}, 2],
        [tawami.supported_supported, tawami.fatigue_two_way, {"delta": 2, "F": unknown1}, 6],
        [tawami.fixed_fixed, tawami.fatigue_one_way, {"delta": unknown1, "F": 100}, 6],
        [tawami.fixed_free, tawami.fatigue_two_way, {"delta": unknown1, "F": 100}, 2],
    ]
    for section, sizes in sections:
        for support, fatigue, load, target_S in conditions:
            design = {**EXAMPLE, "section": section, "sizes": sizes, "support": support, "fatigue": fatigue, **load}
            limits = advice.find_limits(design, target_S, target_S_f=1.5)
            assert len(limits) >= 2                                                                 # 長さと、決まっている値は、どの条件でも直し方がある
            for variable_name, limit, direction, table in limits:
                assert table.loc[variable_name, "値"] == limit                                      # 丸めた値で、計算し直しているか
                assert table.loc["S", "値"] >= target_S and table.loc["S_f", "値"] >= 1.5
                assert table.loc["S", "値"] < 1.05*target_S or table.loc["S_f", "値"] < 1.05*1.5    # どちらかの目標に、ほぼちょうどか（余分に厳しくしていないか）


def test_round_safely():
    """「以上」は切り上げ、「以下」は切り捨てて、有効数字3桁になるか"""
    assert advice.round_safely(20.42, "以上") == 20.5
    assert advice.round_safely(0.3777, "以下") == 0.377
    assert advice.round_safely(12345, "以上") == 12400


def test_size_problem():
    """穴が断面より大きいときだけ、直し方の文を返すか"""
    assert advice.size_problem({"w": 5, "h": 0.7}) == ""
    assert advice.size_problem({"d": 2, "d_in": 1}) == ""
    assert "直径" in advice.size_problem({"d": 2, "d_in": 2})
    assert "高さ" in advice.size_problem({"w": 5, "h": 2, "w_in": 3, "h_in": 2.5})


def test_dimension_range():
    """グラフに使う表が、今の値と、目標を満たす限界の値の、両方を含む範囲で計算されるか"""
    limits = advice.find_limits(EXAMPLE, target_S=2, target_S_f=1.5)
    heights = [table.loc["h", "値"] for table in advice.calculate_dimension_range(EXAMPLE, "h", limits)]
    assert min(heights) < 0.377 and max(heights) > 0.7
    hollow = {**EXAMPLE, "section": tawami.hollow_circle, "sizes": {"d": 2, "d_in": 1.9}}
    for table in advice.calculate_dimension_range(hollow, "d", []):                                 # 穴より小さい断面は、計算しない
        assert table.loc["d", "値"] > 1.9
