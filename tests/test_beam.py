"""計算結果が変わっていないかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。全部合っていれば「passed」と表示される。
"""
import math               # 円周率と、数値の比較に使う
import threading          # 2つの計算を、同時に動かすために使う
import mpmath             # sympy が、数値の計算に使っているライブラリ
import pytest             # テスト用のライブラリ
import tawami             # 調べるプログラム
from tawami.solver import check_sizes            # 断面の形になる寸法かを確かめる関数
from tawami.supports import forces_along_beam    # せん断力図と曲げモーメント図の計算


def is_close(actual, expected):
    """2つの数値が、0.1 [%] 以内で一致しているか"""
    return math.isclose(actual, expected, rel_tol=1e-3)


def test_safety_factors():
    """使い方1：決まった寸法の、押す力と2つの安全率"""
    result = tawami.solve_beam(
        tawami.rectangle(w=5, h=0.7),
        tawami.fixed_free(E=2300, l=15, delta=2, F=tawami.unknown1),
        tawami.bending_stress(sigma_B=45, S=tawami.unknown2),
        tawami.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=tawami.unknown3),
    )
    assert is_close(result.loc["F", "値"], 0.5844)       # assert：右が正しくなければ、テストを失敗にする
    assert is_close(result.loc["sigma", "値"], 21.47)
    assert is_close(result.loc["S", "値"], 2.096)
    assert is_close(result.loc["S_f", "値"], 0.8093)


def test_number_of_pushes():
    """使い方2：壊れるまでの回数"""
    result = tawami.solve_beam(
        tawami.rectangle(w=5, h=0.7),
        tawami.fixed_free(E=2300, l=15, delta=2, F=tawami.unknown1),
        tawami.bending_stress(sigma_B=45, S=tawami.unknown2),
        tawami.fatigue_one_way(a=1.9, b=0.15, N=tawami.unknown3, S_f=1),
    )
    assert is_close(result.loc["N", "値"], 1.657e5)


def test_height_for_target():
    """使い方3：100万回押しても、疲労破壊に対する安全率が 1.5 になる高さ"""
    result = tawami.solve_beam(
        tawami.rectangle(w=5, h=tawami.unknown1),
        tawami.fixed_free(E=2300, l=15, delta=2, F=tawami.unknown2),
        tawami.bending_stress(sigma_B=45, S=tawami.unknown3),
        tawami.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=1.5),
    )
    assert is_close(result.loc["h", "値"], 0.3777)
    assert is_close(result.loc["F", "値"], 0.09177)
    assert is_close(result.loc["S", "値"], 3.886)


def test_two_way():
    """両振り：安全率と壊れるまでの回数が、解説の5.6節と5.7節の式の値と合うか"""
    a, b, N = 1.9, 0.15, 1e6
    section = tawami.rectangle(w=5, h=0.7)
    support = tawami.fixed_free(E=2300, l=15, delta=2, F=tawami.unknown1)
    stress = tawami.bending_stress(sigma_B=45, S=tawami.unknown2)
    result = tawami.solve_beam(section, support, stress, tawami.fatigue_two_way(a=a, b=b, N=N, S_f=tawami.unknown3))
    S = result.loc["S", "値"]                             # 一発破壊に対する安全率
    assert is_close(result.loc["S_f", "値"], a*S/N**b)
    result = tawami.solve_beam(section, support, stress, tawami.fatigue_two_way(a=a, b=b, N=tawami.unknown3, S_f=1))
    assert is_close(result.loc["N", "値"], (a*S)**(1/b))


def add_strips(width_at, height):
    """断面を、横に長い薄い帯に分けて足し合わせ、[断面二次モーメント I, 中立軸から遠い方の端までの距離 e] を返す（断面の関数とは別の方法）

    width_at：下の端からの高さを渡すと、そこの幅を返す関数
    """
    count = 4000                                          # 帯の数
    strip = height/count                                  # 帯1本の高さ
    positions = [(step + 0.5)*strip for step in range(count)]                                 # それぞれの帯の、下の端からの高さ
    areas = [width_at(position)*strip for position in positions]                              # それぞれの帯の面積
    axis = sum(area*position for area, position in zip(areas, positions))/sum(areas)          # 図心の高さ（中立軸は、ここを通る）
    I = sum(area*(position - axis)**2 for area, position in zip(areas, positions))            # 面積 × 中立軸からの距離の2乗 の合計
    return [I, max(axis, height - axis)]


def test_new_sections():
    """楕円形から後の9種類の断面で、I と e が、薄い帯に分けて足し合わせた値と合うか"""
    w, w_narrow, h, t_f, t_w = 9, 4, 6, 1, 1.5
    plates = {"w": w, "h": h, "t_f": t_f, "t_w": t_w}
    # [断面の関数, 下の端から y の高さの所の幅]（lambda y: …：y を渡すと … を返す、短い関数）
    sections = [
        [tawami.ellipse(w=w, h=h),                       lambda y: w*math.sqrt(1 - (2*y/h - 1)**2)],
        [tawami.triangle(w=w, h=h),                      lambda y: w*(1 - y/h)],
        [tawami.trapezoid(w=w, w_narrow=w_narrow, h=h),  lambda y: w - (w - w_narrow)*y/h],
        [tawami.t_shape(**plates),                       lambda y: w if y > h - t_f else t_w],
        [tawami.inverted_u_shape(**plates),              lambda y: w if y > h - t_f else 2*t_w],
        [tawami.inverted_l_shape(**plates),              lambda y: w if y > h - t_f else t_w],
        [tawami.i_shape(**plates),                       lambda y: w if y > h - t_f or y < t_f else t_w],
        [tawami.h_shape(**plates),                       lambda y: w if abs(y - h/2) < t_f/2 else 2*t_w],
        [tawami.c_shape(**plates),                       lambda y: w if y > h - t_f or y < t_f else t_w],
    ]
    for section, width_at in sections:
        result = tawami.solve_beam(section, tawami.fixed_free(E=2300, l=60, delta=2, F=tawami.unknown1))
        I, e = add_strips(width_at, h)
        assert is_close(result.loc["I", "値"], I)
        assert is_close(result.loc["Z", "値"], I/e)


def test_all_sections_and_supports():
    """断面5種類 × 支え方6種類の全部で、解説（docs/）の一般式の値と合うか"""
    E, l, delta, sigma_B = 2300, 15, 2, 45
    # [断面の関数, 断面二次モーメント I, 中立軸から端までの距離 e] … 解説の2.2節の表
    sections = [
        [tawami.rectangle(w=5, h=0.7),                      5*0.7**3/12,               0.7/2],
        [tawami.hollow_rectangle(w=5, h=2, w_in=3, h_in=1), (5*2**3 - 3*1**3)/12,      2/2],
        [tawami.circle(d=1.5),                              math.pi*1.5**4/64,         1.5/2],
        [tawami.hollow_circle(d=2, d_in=1),                 math.pi*(2**4 - 1**4)/64,  2/2],
        [tawami.t_shape(w=6, h=2, t_f=0.8, t_w=0.8),        1.1712,                    1.43333],    # 解説の2.3節の計算例
    ]
    # [支え方の関数, たわみの係数 C_delta, 曲げモーメントの係数 C_M] … 解説の3.1節の表
    supports = [
        [tawami.fixed_free,          3,   1],
        [tawami.supported_supported, 48,  4],
        [tawami.fixed_fixed,         192, 8],
        [tawami.fixed_free_distributed,          8,     2],
        [tawami.supported_supported_distributed, 384/5, 8],
        [tawami.fixed_fixed_distributed,         384,   12],
    ]
    for section, I, e in sections:                        # 断面を1つずつ取り出し、
        for support, C_delta, C_M in supports:            # 支え方6種類と組み合わせて計算する
            result, answer_names = tawami.calculate_beam(
                section,
                support(E=E, l=l, delta=delta, F=tawami.unknown1),
                tawami.bending_stress(sigma_B=sigma_B, S=tawami.unknown2),
            )
            F = C_delta*E*I*delta/l**3                    # 押す力（解説の3.2節の式）
            sigma = (F*l/C_M) / (I/e)                     # 曲げ応力 ＝ 曲げモーメント ÷ 断面係数
            assert is_close(result.loc["F", "値"], F)
            assert is_close(result.loc["S", "値"], sigma_B/sigma)


def test_wrong_number_of_unknowns():
    """unknown の数が合わないときは、計算せずにエラーで止まるか"""
    with pytest.raises(ValueError):                       # この中で ValueError が起きれば、テストは成功になる
        tawami.solve_beam(
            tawami.rectangle(w=5, h=tawami.unknown1),
            tawami.fixed_free(E=2300, l=15, delta=2, F=tawami.unknown2),
        )


def test_wrong_values():
    """0 以下の値や、大きすぎる穴や板の厚みがあるときだけ、解く前に、直し方の文を出して止まるか"""
    support = tawami.fixed_free(E=2300, l=15, delta=2, F=tawami.unknown1)
    plates = {"w": 5, "h": 2, "t_f": 1.2, "t_w": 1}
    check_sizes([tawami.hollow_circle], {"d_in": 3})      # 断面の直径が、まだ決まっていないときは、止まらない
    tawami.calculate_beam(tawami.t_shape(**plates), support)    # 横の板が1枚なら、高さに収まる
    for section, words in [
        [tawami.rectangle(w=5, h=0),                            "断面の高さ h には、0 より大きい数値"],
        [tawami.rectangle(w=-5, h=0.7),                         "断面の幅 w には、0 より大きい数値"],
        [tawami.hollow_circle(d=2, d_in=2),                     "直径"],
        [tawami.hollow_rectangle(w=5, h=2, w_in=3, h_in=2.5),   "高さ"],
        [tawami.i_shape(**plates),                              "横の板（2枚）"],    # 2枚だと、合計が高さを超える
        [tawami.inverted_u_shape(w=5, h=2, t_f=1.2, t_w=2.5),   "縦の板（2枚）"],
    ]:
        with pytest.raises(ValueError, match=words):      # match：エラーの文に、この言葉が入っているか
            tawami.calculate_beam(section, support)


def test_same_unknown_twice():
    """正方形のように、同じ unknown1 を2か所に書いて、2つの寸法をそろえられるか"""
    result = tawami.solve_beam(
        tawami.rectangle(w=tawami.unknown1, h=tawami.unknown1),
        tawami.fixed_free(E=2300, l=15, delta=0.7, F=1),
        tawami.bending_stress(sigma_B=45, S=tawami.unknown2),
        tawami.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=tawami.unknown3),
    )
    assert is_close(result.loc["w", "値"], (4*1*15**3/(2300*0.7))**(1/4))                        # 力の式 F = E*w*h^3*δ/(4*l^3) に w = h を入れて、解いたもの
    assert result.loc["w", "値"] == result.loc["h", "値"]


def test_forces_along_beam():
    """梁の位置ごとの曲げモーメントの最大値が、支え方の関数で計算した M と合うか。せん断力が、曲げモーメントの傾きと合うか"""
    for support in [
        tawami.fixed_free, tawami.supported_supported, tawami.fixed_fixed,
        tawami.fixed_free_distributed, tawami.supported_supported_distributed, tawami.fixed_fixed_distributed,
    ]:
        table, answer_names = tawami.calculate_beam(
            tawami.rectangle(w=5, h=0.7),
            support(E=2300, l=15, delta=2, F=tawami.unknown1),
        )
        positions, shear_forces, moments = forces_along_beam(support, 15, table.loc["F", "値"])
        assert is_close(max(abs(moment) for moment in moments), table.loc["M", "値"])
        for step in range(len(positions) - 1):            # となり合う2つの位置ごとに、傾きを計算する
            distance = positions[step + 1] - positions[step]
            if distance > 0:                              # 中央の、すぐ左とすぐ右の組は、同じ位置なので飛ばす
                average_shear_force = (shear_forces[step] + shear_forces[step + 1])/2
                assert is_close((moments[step + 1] - moments[step])/distance, average_shear_force)
    with pytest.raises(ValueError):                       # 支え方の関数でないものを渡すと、止まるか
        forces_along_beam("片持ち梁", 15, 1)


def test_two_calculations_at_once():
    """操作画面を2つ開いたときのように、同時に計算しても、全部終わるか。計算の桁数の設定が、変わっていないか"""
    digits_before = mpmath.mp.prec

    def calculate_many_times():
        for count in range(3):                            # solve_beam は、直し方を求めるために、1回で10回以上計算する
            test_height_for_target()

    threads = [threading.Thread(target=calculate_many_times, daemon=True) for number in range(2)]    # daemon=True：計算が終わらなくても、テストは終われるようにする
    for thread in threads:
        thread.start()                                    # 1つ目の計算が終わるのを待たずに、2つ目を始める
    for thread in threads:
        thread.join(timeout=30)                           # 終わるまで待つ（30秒で、待つのをやめる）
        assert not thread.is_alive()
    assert mpmath.mp.prec == digits_before
