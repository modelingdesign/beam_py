"""solve_beam が表示する、答え、判定、直し方、強くする向きを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
capsys は、print で表示された文字を受け取るための、pytest の道具。
"""
import pytest                                               # テスト用のライブラリ
import tawami                                               # 調べるプログラム
from tawami import unknown1, unknown2, unknown3, unknown4   # 知りたい値に書く変数

# 解説の1.4節の計算例（ABS樹脂の片持ち梁を、2 [mm] たわませて100万回押す）の、断面のほかの関数
SUPPORT = tawami.fixed_free(E=2300, l=15, delta=2, F=unknown1)
STRESS = tawami.bending_stress(sigma_B=45, S=unknown2)
FATIGUE = tawami.fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown3)


def test_printed_result(capsys):
    """答えの後に、判定、注意、直し方、強くする向きが、正しい値で表示されるか"""
    tawami.solve_beam(tawami.rectangle(w=5, h=0.7), SUPPORT, STRESS, FATIGUE)
    printed_text = capsys.readouterr().out
    words = [
        "長方形断面", "【答え】", "【判定】× 壊れます", "約17万回くり返すと", "注意：たわみが、長さの1/10（1.5 [mm]）より大きい",
        "【直し方】", "S は 2 以上、S_f は 1.5 以上", "20.5 [mm] 以上", "0.377 [mm] 以下",     # 直し方の値は、解説の1.4節の値を、安全な方へ丸めたもの
        "【強くする向き】たわみが決まっているときは", "sigma_B * l^2 / (E * h * delta) に比例します",
    ]
    positions = [printed_text.index(word) for word in words]    # index：その言葉が、何文字目にあるか（無ければエラーになる）
    assert positions == sorted(positions)                       # 上の順番で出ているか


def test_targets(capsys):
    """安全率の目標を変えられるか。unknown を1つ多く書くと、目標をちょうど満たす値が求まるか"""
    result = tawami.solve_beam(tawami.rectangle(w=5, h=unknown4), SUPPORT, STRESS, FATIGUE, target_S=6, show_figure=False)
    assert result.loc["S", "値"] == 6 and result.loc["S_f", "値"] > 1.5
    printed_text = capsys.readouterr().out
    assert "長方形断面" not in printed_text                     # show_figure=False なので、模式図は表示しない
    assert "【判定】○ 壊れません" in printed_text and "【変えてよい範囲】" in printed_text


def test_fewer_functions(capsys):
    """疲労や応力の関数を並べなくても、計算できた分だけ表示するか"""
    tawami.solve_beam(tawami.rectangle(w=5, h=0.7), SUPPORT, STRESS)
    printed_text = capsys.readouterr().out
    assert "【判定】○ 壊れません\n1回力をかけても" in printed_text and "S は 2 以上）" in printed_text
    tawami.solve_beam(tawami.rectangle(w=5, h=0.7), SUPPORT)
    printed_text = capsys.readouterr().out
    assert "【答え】" in printed_text and "【判定】" not in printed_text


def test_reason_in_error():
    """計算できないときは、エラーの文に、理由も書いてあるか"""
    with pytest.raises(ValueError, match="断面の幅を 0.1 .* まで変えても、安全率は、S が 2.09、S_f が 0.809 にしかならず"):    # match：エラーの文に、この形の文が入っているか（.* は、どんな文字でもよい）
        tawami.solve_beam(tawami.rectangle(w=unknown4, h=0.7), SUPPORT, STRESS, FATIGUE)
