"""グラフの線と点が、計算結果と合っているかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。グラフは作るだけで、画面には出さない。
"""
import math                                       # 数値の比較に使う
import beam                                       # 調べるプログラム
from beam.strength import breaking_amplitudes     # S-N曲線の線を引くための計算


def is_close(actual, expected):
    """2つの数値が、0.1 [%] 以内で一致しているか"""
    return math.isclose(actual, expected, rel_tol=1e-3)


def calculate_cantilever(h, N, S_f):
    """ABS樹脂の片持ち梁を計算して、結果の表を返す"""
    table, answer_names = beam.calculate_beam(
        beam.rectangle(w=5, h=h),
        beam.fixed_free(E=2300, l=15, delta=2, F=beam.unknown1),
        beam.bending_stress(sigma_B=45, S=beam.unknown2),
        beam.fatigue(a=1.9, b=0.15, N=N, S_f=S_f),
    )
    return table


def test_goodman():
    """修正グッドマン線図：この梁の点は曲げ応力の半分の所に、壊れる応力の点は境目の線の上にあるか"""
    table = calculate_cantilever(h=0.7, N=1e6, S_f=beam.unknown3)
    limit_line, one_way_line, breaking_point, beam_point = beam.plot_goodman(table).data    # 描いた順に、線と点を取り出す
    assert is_close(beam_point.x[0], table.loc["sigma", "値"]/2)
    assert is_close(beam_point.y[0], table.loc["sigma", "値"]/2)
    sigma_B, sigma_w = limit_line.x[1], limit_line.y[0]                                     # 境目の線の両端
    assert is_close(breaking_point.y[0]/sigma_w + breaking_point.x[0]/sigma_B, 1)           # 解説の5.3節の、直線の式


def test_sn_curve():
    """S-N曲線：線を引くための式が、疲労の部品で計算した結果と合うか"""
    table = calculate_cantilever(h=0.7, N=beam.unknown3, S_f=1)                             # S_f=1：ちょうど壊れる回数 N を求める
    two_way, one_way = breaking_amplitudes(a=1.9, b=0.15, N=table.loc["N", "値"], sigma_B=45)
    assert is_close(two_way, table.loc["sigma_w", "値"])                                    # 両振り：表の sigma_w と同じ
    assert is_close(one_way, table.loc["sigma", "値"]/2)                                    # 片振り：この梁の応力振幅と同じ
    one_way_line, two_way_line, breaking_point, beam_point = beam.plot_sn_curve(table).data
    assert is_close(beam_point.x[0], table.loc["N", "値"])
    assert is_close(beam_point.y[0], breaking_point.y[0])                                   # ちょうど壊れるので、2つの点が重なる
    assert one_way_line.x[0] <= beam_point.x[0] <= one_way_line.x[-1]                       # 点が、線を引いた範囲の中にある


def test_safety_factors():
    """寸法を変えたときの安全率：渡した表の値と、目標の値が、そのまま描かれるか"""
    tables = [calculate_cantilever(h=0.3, N=1e6, S_f=beam.unknown3), calculate_cantilever(h=0.7, N=1e6, S_f=beam.unknown3)]
    static_line, static_target, fatigue_line, fatigue_target = beam.plot_safety_factors(tables, "h", target_S=2, target_S_f=1.5).data
    for step in [0, 1]:                                                                     # 1つ目の表と、2つ目の表
        assert static_line.x[step] == fatigue_line.x[step] == tables[step].loc["h", "値"]
        assert static_line.y[step] == tables[step].loc["S", "値"]
        assert fatigue_line.y[step] == tables[step].loc["S_f", "値"]
    assert list(static_target.y) == [2, 2]
    assert list(fatigue_target.y) == [1.5, 1.5]
