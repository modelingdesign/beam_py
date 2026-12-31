"""計算結果が変わっていないかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。全部合っていれば「passed」と表示される。
"""
import math               # 円周率と、数値の比較に使う
import pytest             # テスト用のライブラリ
import beam               # 調べるプログラム


def is_close(actual, expected):
    """2つの数値が、0.1 [%] 以内で一致しているか"""
    return math.isclose(actual, expected, rel_tol=1e-3)


def test_safety_factors():
    """使い方1：決まった寸法の、押す力と2つの安全率"""
    result = beam.solve_beam(
        beam.rectangle(w=5, h=0.7),
        beam.fixed_free(E=2300, l=15, delta=2, F=beam.unknown1),
        beam.bending_stress(sigma_B=45, S=beam.unknown2),
        beam.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=beam.unknown3),
    )
    assert is_close(result.loc["F", "値"], 0.5844)       # assert：右が正しくなければ、テストを失敗にする
    assert is_close(result.loc["sigma", "値"], 21.47)
    assert is_close(result.loc["S", "値"], 2.096)
    assert is_close(result.loc["S_f", "値"], 0.8093)


def test_number_of_pushes():
    """使い方2：壊れるまでの回数"""
    result = beam.solve_beam(
        beam.rectangle(w=5, h=0.7),
        beam.fixed_free(E=2300, l=15, delta=2, F=beam.unknown1),
        beam.bending_stress(sigma_B=45, S=beam.unknown2),
        beam.fatigue_one_way(a=1.9, b=0.15, N=beam.unknown3, S_f=1),
    )
    assert is_close(result.loc["N", "値"], 1.657e5)


def test_height_for_target():
    """使い方3：100万回押しても、疲労破壊に対する安全率が 1.5 になる高さ"""
    result = beam.solve_beam(
        beam.rectangle(w=5, h=beam.unknown1),
        beam.fixed_free(E=2300, l=15, delta=2, F=beam.unknown2),
        beam.bending_stress(sigma_B=45, S=beam.unknown3),
        beam.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=1.5),
    )
    assert is_close(result.loc["h", "値"], 0.3777)
    assert is_close(result.loc["F", "値"], 0.09177)
    assert is_close(result.loc["S", "値"], 3.886)


def test_two_way():
    """両振り：安全率と壊れるまでの回数が、解説の5.6節と5.7節の式の値と合うか"""
    a, b, N = 1.9, 0.15, 1e6
    section = beam.rectangle(w=5, h=0.7)
    support = beam.fixed_free(E=2300, l=15, delta=2, F=beam.unknown1)
    stress = beam.bending_stress(sigma_B=45, S=beam.unknown2)
    result = beam.solve_beam(section, support, stress, beam.fatigue_two_way(a=a, b=b, N=N, S_f=beam.unknown3))
    S = result.loc["S", "値"]                             # 一発破壊に対する安全率
    assert is_close(result.loc["S_f", "値"], a*S/N**b)
    result = beam.solve_beam(section, support, stress, beam.fatigue_two_way(a=a, b=b, N=beam.unknown3, S_f=1))
    assert is_close(result.loc["N", "値"], (a*S)**(1/b))


def test_all_sections_and_supports():
    """断面4種類 × 支え方3種類の全部で、解説（docs/）の一般式の値と合うか"""
    E, l, delta, sigma_B = 2300, 15, 2, 45
    # [断面の部品, 断面二次モーメント I, 中立軸から端までの距離 e] … 解説の2.2節の表
    sections = [
        [beam.rectangle(w=5, h=0.7),                      5*0.7**3/12,               0.7/2],
        [beam.hollow_rectangle(w=5, h=2, w_in=3, h_in=1), (5*2**3 - 3*1**3)/12,      2/2],
        [beam.circle(d=1.5),                              math.pi*1.5**4/64,         1.5/2],
        [beam.hollow_circle(d=2, d_in=1),                 math.pi*(2**4 - 1**4)/64,  2/2],
    ]
    # [支え方の関数, たわみの係数 C_delta, 曲げモーメントの係数 C_M] … 解説の3.1節の表
    supports = [
        [beam.fixed_free,          3,   1],
        [beam.supported_supported, 48,  4],
        [beam.fixed_fixed,         192, 8],
    ]
    for section, I, e in sections:                        # 断面を1つずつ取り出し、
        for support, C_delta, C_M in supports:            # 支え方3種類と組み合わせて計算する
            result = beam.solve_beam(
                section,
                support(E=E, l=l, delta=delta, F=beam.unknown1),
                beam.bending_stress(sigma_B=sigma_B, S=beam.unknown2),
            )
            F = C_delta*E*I*delta/l**3                    # 押す力（解説の3.2節の式）
            sigma = (F*l/C_M) / (I/e)                     # 曲げ応力 ＝ 曲げモーメント ÷ 断面係数
            assert is_close(result.loc["F", "値"], F)
            assert is_close(result.loc["S", "値"], sigma_B/sigma)


def test_wrong_number_of_unknowns():
    """unknown の数が合わないときは、計算せずにエラーで止まるか"""
    with pytest.raises(ValueError):                       # この中で ValueError が起きれば、テストは成功になる
        beam.solve_beam(
            beam.rectangle(w=5, h=beam.unknown1),
            beam.fixed_free(E=2300, l=15, delta=2, F=beam.unknown2),
        )
