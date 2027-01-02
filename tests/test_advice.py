"""答えの求め方、判定、直し方、強くする向きが、安全率の計算と合っているかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import math                                                 # 数値の比較に使う
import pytest                                               # テスト用のライブラリ
import tawami                                               # 調べるプログラム
from tawami import advice                                   # 判定と直し方
from tawami import unknown1, unknown2, unknown3, unknown4   # 知りたい値に書く変数
from tawami.solver import calculate_beam, change_values     # 計算だけをする関数と、値を替えて作り直す関数

TARGETS = {"S": 2, "S_f": 1.5}                              # 安全率の目標


def example_parts(**new_values):
    """解説の1.4節の計算例（ABS樹脂の片持ち梁を、2 [mm] たわませて100万回押す）の、関数を並べたリストを返す

    new_values：替えたい値。example_parts(h=1, delta=3) と書くと、{"h": 1, "delta": 3} という辞書になって入る
    """
    parts = [
        tawami.rectangle(w=5, h=0.7),
        tawami.fixed_free(E=2300, l=15, delta=2, F=unknown1),
        tawami.bending_stress(sigma_B=45, S=unknown2),
        tawami.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown3),
    ]
    return change_values(parts, new_values)


def is_close(actual, expected):
    """2つの数値が、0.1 [%] 以内で一致しているか"""
    return math.isclose(actual, expected, rel_tol=1e-3)


def find_limits(parts, targets):
    """parts を計算して、直し方の値を求める"""
    table = advice.calculate_for_targets(parts, targets)
    return advice.find_limits(parts, table, advice.find_powers(parts, table), targets)


def judge_heading(parts, target_S, target_S_f):
    """parts を計算して、判定の見出しだけを返す"""
    table, answer_names = calculate_beam(*parts)
    heading, explanation = advice.judge_beam(table, {"S": target_S, "S_f": target_S_f})
    return heading


def test_judge():
    """2つの安全率に合わせて、判定が変わるか（計算例の安全率は、S が約2.1、S_f が約0.81）"""
    assert judge_heading(example_parts(), 2, 1.5) == "× 壊れます"                                 # S_f が 1 未満
    assert judge_heading(example_parts(delta=5), 2, 1.5) == "× 壊れます"                          # S も 1 未満
    assert judge_heading(example_parts(delta=1.5), 3, 1.5) == "△ 曲がったまま、戻らないおそれがあります"     # S が目標の 3 未満
    assert judge_heading(example_parts(delta=1.5), 2, 1.5) == "△ 余裕が足りません"                # S は目標以上で、S_f だけが目標の 1.5 未満
    assert judge_heading(example_parts(delta=1), 2, 1.5) == "○ 壊れません"                        # どちらも目標以上
    assert judge_heading(example_parts()[:3], 2, 1.5) == "○ 壊れません"                           # 疲労の関数を並べないときは、S だけで判定する（[:3]：初めの3つ）


def test_breaking_count():
    """壊れるまでの回数が、解説の5.7節の式で計算した値（約17万回）と合うか。少なすぎる回数は、数字で出さないか"""
    table, answer_names = calculate_beam(*example_parts())
    assert "約17万回" in advice.judge_beam(table, TARGETS)[1]
    weak_table, answer_names = calculate_beam(*example_parts(delta=4))                              # S は 1 より少し大きいが、すぐに疲労で壊れる
    assert "1000回もくり返さないうちに" in advice.judge_beam(weak_table, TARGETS)[1]
    for fatigue in [tawami.fatigue_one_way, tawami.fatigue_two_way]:                                # 判定に使う回数は、疲労の関数で求めた回数と同じか
        table, answer_names = calculate_beam(*example_parts()[:3], fatigue(a=1.9, b=0.15, N=unknown3, S_f=1))
        assert is_close(tawami.fatigue.breaking_count(table["値"]), table.loc["N", "値"])
        assert "ちょうど壊れる計算です" in advice.judge_beam(table, TARGETS)[1]                     # 安全率がちょうど 1 なので、「壊れない計算です」とは書かない


def test_limits_of_example():
    """直し方の値が、解説の1.4節の値（高さは 0.3777 [mm]）を、安全な方へ丸めたものになるか"""
    limits = find_limits(example_parts(), TARGETS)
    assert [[variable_name, limit, direction] for variable_name, [limit, direction, limit_table] in limits.items()] == [["l", 20.5, "以上"], ["h", 0.377, "以下"], ["delta", 1.07, "以下"]]


def test_one_unknown():
    """知りたい値が1つのとき：その値と、2つの安全率が求まるか"""
    table = advice.calculate_for_targets(example_parts(), TARGETS)
    assert is_close(table.loc["F", "値"], 0.5844) and is_close(table.loc["S", "値"], 2.096)         # 解説の1.4節の、1つ目の例
    # ボタンの設計例の2節：高さを 1.0 [mm] に決めてから、力が 1 [N] になる幅を求める
    table = advice.calculate_for_targets(example_parts(l=15, delta=0.7, F=1, h=1.0, w=unknown1), TARGETS)
    assert is_close(table.loc["w", "値"], 8.385)


def test_two_unknowns():
    """安全率のほかに、知りたい値が2つのとき：厳しい方の安全率が、ちょうど目標になる値が求まるか"""
    table = advice.calculate_for_targets(example_parts(h=unknown4), TARGETS)
    assert is_close(table.loc["h", "値"], 0.3777) and is_close(table.loc["F", "値"], 0.09177)       # 解説の1.4節の、2つ目の例
    table = advice.calculate_for_targets(example_parts(h=unknown4), {"S": 6, "S_f": 1.5})           # S の目標を大きくすると、S の方が厳しくなる
    assert table.loc["S", "値"] == 6 and table.loc["S_f", "値"] > 1.5
    table = advice.calculate_for_targets(example_parts(N=unknown4), {"S": 6, "S_f": 1})             # 回数を求めるときは、いつも S_f の目標に合わせる
    assert is_close(table.loc["N", "値"], 1.657e5)                                                  # example.py の使い方2と同じ、壊れるまでの回数
    table = advice.calculate_for_targets(example_parts(l=15, delta=0.7, F=1, w=unknown1, h=unknown4), TARGETS)    # 幅と高さを、同時に求める
    assert is_close(table.loc["h", "値"], 1.079) and is_close(table.loc["w", "値"], 6.674)
    table = advice.calculate_for_targets(example_parts(h=unknown4)[:3], TARGETS)                    # 疲労の関数を並べないときは、S を目標に合わせる
    assert table.loc["S", "値"] == 2


def test_typed_factors():
    """安全率を数字で決めると、ちょうどその安全率になる値が求まるか。決めなかった方の安全率は、計算されるか"""
    for S in [1.5, 3]:
        height = 2*(45/S)*15**2/(3*2300*2)                                                          # 片持ち梁の応力の式を、高さ h について解いたもの（ボタンの設計例の4節）
        table = advice.calculate_for_targets(example_parts(S=S, h=unknown2), TARGETS)
        assert table.loc["S", "値"] == S and is_close(table.loc["h", "値"], height)
    table = advice.calculate_for_targets(example_parts(S_f=1.5, h=unknown3), TARGETS)
    assert is_close(table.loc["h", "値"], 0.3777) and is_close(table.loc["S", "値"], 3.886)         # 解説の1.4節の、2つ目の例
    table = advice.calculate_for_targets(example_parts(S=3, S_f=1, h=unknown2, N=unknown3), TARGETS)    # 2つとも決めて、回数も求める
    assert is_close(table.loc["N", "値"]**0.15, 1.9*(2*3 - 1))                                      # 解説の5.7節の、片振りの式（N^b = a(2S - 1)）


def test_impossible_unknowns():
    """決められない組み合わせは、間違った答えを出さずに、止まるか"""
    for impossible_parts in [
        example_parts(F=1, N=unknown1), example_parts(F=1, sigma_B=unknown1),                       # 力とたわみの両方が決まっているのに、寸法を求めていない
        example_parts(w=unknown4),                                                                  # たわみが決まっていると、幅と力は、1組に決まらない
    ]:
        with pytest.raises(ValueError):
            advice.calculate_for_targets(impossible_parts, TARGETS)


def test_cautions():
    """計算と実物の差が大きくなる条件に当てはまるときだけ、注意が出るか"""
    def caution_count(parts):
        """parts を計算し、注意の数を返す"""
        return len(advice.find_cautions(parts, calculate_beam(*parts)[0]))
    def both_ends_fixed(delta):
        """計算例の支え方を、両端固定梁に替える"""
        return [tawami.rectangle(w=5, h=0.7), tawami.fixed_fixed(E=2300, l=15, delta=delta, F=unknown1), *example_parts()[2:]]
    assert caution_count(example_parts(delta=1.4)) == 0                                             # たわみは、長さ 15 [mm] の1/10まで
    assert caution_count(example_parts(delta=1.6)) == 1
    assert caution_count(both_ends_fixed(delta=0.3)) == 0                                           # 両端固定梁では、高さ 0.7 [mm] の半分まで
    assert caution_count(both_ends_fixed(delta=0.4)) == 1
    assert caution_count(example_parts(delta=0.5, l=6)) == 1                                        # 長さは、高さの10倍（7 [mm]）以上
    assert caution_count(example_parts(delta=1, N=1e7)) == 1                                        # 回数は、1万回から100万回


def test_all_limits_meet_targets():
    """断面、支え方、力のかけ方、知りたい値を変えても、直し方の値で計算すれば、2つの安全率が目標以上になるか"""
    sections = [
        tawami.rectangle(w=5, h=0.7),
        tawami.hollow_rectangle(w=5, h=2, w_in=3, h_in=1),
        tawami.circle(d=1.5),
        tawami.hollow_circle(d=2, d_in=1),
        tawami.t_shape(w=6, h=2, t_f=0.8, t_w=0.8),
    ]
    # [支え方の関数, 疲労の関数, 先に決まっている値と、知りたい値, S の目標]（S の目標が 6 のときは、疲労破壊より、一発破壊の目標で寸法が決まる）
    conditions = [
        [tawami.fixed_free, tawami.fatigue_one_way, {"E": 2300, "delta": 2, "F": unknown1}, 2],
        [tawami.supported_supported, tawami.fatigue_two_way, {"E": 2300, "delta": 2, "F": unknown1}, 6],
        [tawami.fixed_fixed, tawami.fatigue_one_way, {"E": 2300, "delta": unknown1, "F": 100}, 6],
        [tawami.fixed_free, tawami.fatigue_two_way, {"delta": 2, "F": 1, "E": unknown1}, 2],
        [tawami.supported_supported_distributed, tawami.fatigue_one_way, {"E": 2300, "delta": unknown1, "F": 10}, 2],
    ]
    for section in sections:
        for support, fatigue, load, target_S in conditions:
            parts = [section, support(l=15, **load), tawami.bending_stress(sigma_B=45, S=unknown2), fatigue(a=1.9, b=0.15, N=1e6, S_f=unknown3)]
            limits = find_limits(parts, {"S": target_S, "S_f": 1.5})
            assert len(limits) >= 2                                                                 # 長さと、決まっている値は、どの条件でも直し方がある
            for variable_name, [limit, direction, table] in limits.items():
                assert table.loc[variable_name, "値"] == limit                                      # 丸めた値で、計算し直しているか
                assert table.loc["S", "値"] >= target_S and table.loc["S_f", "値"] >= 1.5
                assert table.loc["S", "値"] < 1.05*target_S or table.loc["S_f", "値"] < 1.05*1.5    # どちらかの目標に、ほぼちょうどか（余分に厳しくしていないか）


def test_limits_of_solved_parts():
    """高さを求めた後は、先に決めた値が、ちょうど限界になる。その値が、計算の端数のせいで、1つ隣の数字にならないか"""
    for section in [tawami.rectangle(w=3.4, h=unknown4), tawami.t_shape(w=6, h=unknown4, t_f=0.8, t_w=0.8)]:
        parts = [section, *example_parts(delta=0.7)[1:]]
        height = advice.calculate_for_targets(parts, TARGETS).loc["h", "値"]
        limits = find_limits(parts, TARGETS)
        assert limits["l"][0] == 15 and limits["delta"][0] == 0.7
        assert 0.99*height < limits["h"][0] < height                                                # 求めた高さは、目標を下回らないように、小さい方に丸める


def test_range():
    """グラフに使う表が、今の値と、目標を満たす限界の値の、両方を含む範囲で計算されるか"""
    parts = example_parts()
    table, answer_names = calculate_beam(*parts)
    heights = [table.loc["h", "値"] for table in advice.calculate_range(parts, table, "h", find_limits(parts, TARGETS))]
    assert min(heights) < 0.377 and max(heights) > 0.7
    hollow_parts = [tawami.hollow_circle(d=2, d_in=1.9), *parts[1:]]
    hollow_table, answer_names = calculate_beam(*hollow_parts)
    for table in advice.calculate_range(hollow_parts, hollow_table, "d", {}):                       # 穴より小さい断面は、計算しない
        assert table.loc["d", "値"] > 1.9


def test_powers():
    """安全率が、それぞれの値の何乗に比例するかが、解説の3.1節と4.3節の式から分かる値と合うか"""
    # [断面、長さ、たわみ、力のうち、どれを求めるか, 何乗に比例するか]
    conditions = [
        [example_parts(), {"l": 2, "h": -1, "w": 0, "delta": -1, "E": -1}],                         # たわみが決まっているとき：S = σ_B*l^2/(3*E*(h/2)*δ)
        [example_parts(delta=unknown1, F=1), {"l": -1, "h": 2, "w": 1, "F": -1, "E": 0}],           # 力が決まっているとき：S = σ_B*(w*h^2/6)/(F*l)
        [[tawami.circle(d=1.5), *example_parts()[1:]], {"l": 2, "d": -1, "delta": -1, "E": -1}],    # 円形でも、薄いほど強いのは同じ
        [[tawami.circle(d=1.5), *example_parts(delta=unknown1, F=1)[1:]], {"l": -1, "d": 3, "F": -1, "E": 0}],    # 断面係数が π*d^3/32 なので、3乗に比例する
        [example_parts(F=0.6, h=unknown1), {"l": 1, "w": 1/3, "delta": -2/3, "F": -1/3, "E": -2/3}],    # 力もたわみも決まっているとき：h が一緒に変わる（h^3 = 4*F*l^3/(E*w*δ) を、1つ目の式に入れる）
    ]
    for parts, expected_powers in conditions:
        powers = advice.find_powers(parts, calculate_beam(*parts)[0])
        assert set(powers) == set(expected_powers)
        for variable_name, expected_power in expected_powers.items():
            assert math.isclose(powers[variable_name], expected_power, abs_tol=1e-6), variable_name


def test_proportion():
    """安全率が何に比例するかの分数で計算した「何倍になるか」が、計算し直した安全率と合うか（断面と、先に決まっている値を変えて確かめる）"""
    plates = {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.7}
    sections = [tawami.rectangle(w=5, h=0.7), tawami.hollow_circle(d=2, d_in=1), tawami.t_shape(**plates), tawami.i_shape(**plates)]
    new_values = {"w": 7, "h": 2.5, "d": 2.2, "l": 20, "delta": 1.5, "F": 0.4, "E": 3000, "sigma_B": 60}    # 替えた後の値
    for section in sections:
        for load in [{"delta": 2, "F": unknown1}, {"delta": unknown1, "F": 1}]:
            parts = [section, *example_parts(**load)[1:]]
            table, answer_names = calculate_beam(*parts)
            above, below = advice.find_proportion(parts, advice.find_powers(parts, table))
            adjusted_name = advice.find_adjusted_name(parts)
            new_table, answer_names = calculate_beam(*change_values(parts, {**new_values, adjusted_name: unknown1}))
            ratio = 1                                                                               # 分数が、何倍になるか
            for variable_name, power in above:
                ratio = ratio*(value_of(new_table, variable_name)/value_of(table, variable_name))**power
            for variable_name, power in below:
                ratio = ratio/(value_of(new_table, variable_name)/value_of(table, variable_name))**power
            for factor_name in ["S", "S_f"]:                                                        # 一発破壊と、疲労破壊の、どちらの安全率も、同じ分数に比例する
                assert is_close(new_table.loc[factor_name, "値"]/table.loc[factor_name, "値"], ratio)


def value_of(table, variable_name):
    """結果の表から値を取り出す（e：中立軸から遠い方の端までの距離は、表に無い断面もあるので、I/Z で計算する）"""
    if variable_name == "e":
        return table.loc["I", "値"]/table.loc["Z", "値"]
    return table.loc[variable_name, "値"]


def test_direction():
    """どういう梁ほど壊れにくいかの文が、先に決まっている値に合わせて変わるか"""
    assert "長くて薄い梁ほど" in advice.explain_direction(example_parts())                          # たわみが決まっているとき
    assert "短くて厚い梁ほど" in advice.explain_direction(example_parts(delta=unknown1, F=1))       # 力が決まっているとき
    both_parts = example_parts(F=0.6, h=unknown1)                                                   # 両方が決まっているとき
    assert "断面の高さも一緒に変わります" in advice.explain_direction(both_parts)
    assert advice.find_proportion(both_parts, advice.find_powers(both_parts, calculate_beam(*both_parts)[0])) is None    # 簡単な式にならない
