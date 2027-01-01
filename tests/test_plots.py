"""グラフの線と点が、計算結果と合っているかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。グラフは作るだけで、画面には出さない。
"""
import math                                       # 数値の比較に使う
import tawami                                     # 調べるプログラム
from tawami.fatigue import breaking_amplitude     # S-N曲線の線を引くための計算
from tawami.plots import mark_current_dimension   # 今の寸法の線を足す関数


def is_close(actual, expected):
    """2つの数値が、0.1 [%] 以内で一致しているか"""
    return math.isclose(actual, expected, rel_tol=1e-3)


def calculate_cantilever(fatigue, h, N, S_f):
    """ABS樹脂の片持ち梁を計算して、結果の表を返す（fatigue には、疲労の関数を渡す）"""
    table, answer_names = tawami.calculate_beam(
        tawami.rectangle(w=5, h=h),
        tawami.fixed_free(E=2300, l=15, delta=2, F=tawami.unknown1),
        tawami.bending_stress(sigma_B=45, S=tawami.unknown2),
        fatigue(a=1.9, b=0.15, N=N, S_f=S_f),
    )
    return table


def test_goodman():
    """修正グッドマン線図：この梁の点は、選んだ方（片振りか両振り）の応力の所に、壊れる応力の点は、境目の線の上にあるか"""
    # [疲労の関数, 平均応力は曲げ応力の何倍か, 応力振幅は曲げ応力の何倍か]
    loads = [
        [tawami.fatigue_one_way, 1/2, 1/2],
        [tawami.fatigue_two_way, 0,   1],
    ]
    for fatigue, mean_share, amplitude_share in loads:
        table = calculate_cantilever(fatigue, h=0.7, N=1e6, S_f=tawami.unknown3)
        limit_line, load_line, breaking_point, beam_point = tawami.plot_goodman(table).data  # 描いた順に、線と点を取り出す
        assert is_close(beam_point.x[0], mean_share*table.loc["sigma", "値"])
        assert is_close(beam_point.y[0], amplitude_share*table.loc["sigma", "値"])
        sigma_B, sigma_w = limit_line.x[1], limit_line.y[0]                                  # 境目の線の両端
        assert is_close(breaking_point.y[0]/sigma_w + breaking_point.x[0]/sigma_B, 1)        # 解説の5.3節の、直線の式


def test_sn_curve():
    """S-N曲線：線が選んだ方の1本だけで、疲労の関数で計算した結果と合うか"""
    # [疲労の関数, グラフの題名に入る言葉, 平均応力は応力振幅の何倍か]
    loads = [
        [tawami.fatigue_one_way, "片振り", 1],
        [tawami.fatigue_two_way, "両振り", 0],
    ]
    for fatigue, load_name, mean_ratio in loads:
        table = calculate_cantilever(fatigue, h=0.7, N=tawami.unknown3, S_f=1)              # S_f=1：ちょうど壊れる回数 N を求める
        N, sigma_a = table.loc["N", "値"], table.loc["sigma_a", "値"]
        assert is_close(breaking_amplitude(a=1.9, b=0.15, N=N, sigma_B=45, mean_ratio=mean_ratio), sigma_a)   # 線を引く式と、疲労の関数の計算が合うか
        graph = tawami.plot_sn_curve(table)
        limit_line, breaking_point, beam_point = graph.data                                 # 線が2本以上あれば、ここで止まる
        assert load_name in graph.layout.title.text
        assert is_close(beam_point.x[0], N)
        assert is_close(beam_point.y[0], sigma_a)
        assert is_close(breaking_point.y[0], sigma_a)                                       # ちょうど壊れるので、2つの点が重なる
        assert limit_line.x[0] <= N <= limit_line.x[-1]                                     # 点が、線を引いた範囲の中にある


def test_safety_factors():
    """寸法を変えたときの安全率：渡した表の値と、目標の値が、そのまま描かれるか"""
    tables = [calculate_cantilever(tawami.fatigue_one_way, h=height, N=1e6, S_f=tawami.unknown3) for height in [0.3, 0.7]]  # 高さを変えた、2つの表
    static_line, static_target, fatigue_line, fatigue_target = tawami.plot_safety_factors(tables, "h", target_S=2, target_S_f=1.5).data
    for step in [0, 1]:                                                                     # 1つ目の表と、2つ目の表
        assert static_line.x[step] == fatigue_line.x[step] == tables[step].loc["h", "値"]
        assert static_line.y[step] == tables[step].loc["S", "値"]
        assert fatigue_line.y[step] == tables[step].loc["S_f", "値"]
    assert list(static_target.y) == [2, 2]
    assert list(fatigue_target.y) == [1.5, 1.5]


def test_current_dimension():
    """寸法を変えたときの安全率：今の寸法の線が、渡した値の所に引かれるか"""
    tables = [calculate_cantilever(tawami.fatigue_one_way, h=height, N=1e6, S_f=tawami.unknown3) for height in [0.3, 0.7]]
    graph = mark_current_dimension(tawami.plot_safety_factors(tables, "h", target_S=2, target_S_f=1.5), 0.5)
    assert graph.layout.shapes[0].x0 == graph.layout.shapes[0].x1 == 0.5


def test_beam_forces():
    """曲げモーメント図：線の最大値と、橙の点が、計算した最大曲げモーメント M と合うか。点の位置が、解説の3.3節の図と同じか"""
    # [支え方の関数, 曲げモーメントの大きさが最大になる位置]（長さが 15 [mm] なので、中央は 7.5 [mm]）
    supports = [
        [tawami.fixed_free, {0}],
        [tawami.supported_supported, {7.5}],
        [tawami.fixed_fixed, {0, 7.5, 15}],
        [tawami.fixed_free_distributed, {0}],
        [tawami.supported_supported_distributed, {7.5}],
        [tawami.fixed_fixed_distributed, {0, 15}],
    ]
    for support, largest_positions in supports:
        table, answer_names = tawami.calculate_beam(
            tawami.rectangle(w=5, h=0.7),
            support(E=2300, l=15, delta=2, F=tawami.unknown1),
        )
        graph = tawami.plot_beam_forces(table, support)
        moment_line, *points = [trace for trace in graph.data if trace.yaxis == "y3"]        # 3段目の図の、線と点を取り出す（*points：残り全部をリストで受け取る）
        assert is_close(max(abs(moment) for moment in moment_line.y), table.loc["M", "値"])
        for point in points:
            assert is_close(abs(point.y[0]), table.loc["M", "値"])
        assert {point.x[0] for point in points} == largest_positions                         # { }：同じ値を1つにまとめた集まり。中央の点は2つ重なっている
