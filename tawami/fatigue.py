"""疲労の関数（片振りと両振り）"""
import sympy                                           # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from tawami.variables import sigma, strength, sigma_w  # 曲げ応力の最大値、引張強さ、両振りで N 回で壊れる応力振幅


# 関数の引数と、返す4つの値（模式図、式、変数、関数自身）の説明は、sections.py の最初に書いてある
# N 回くり返したときの、疲労破壊に対する安全率を求める。S_f=1 と書けば、壊れるまでの回数 N も求められる
#   fatigue_one_way（片振り）：片側だけに力をかけて、離す部品（例：押しボタン）
#   fatigue_two_way（両振り）：反対側にも、同じ大きさの力をかける部品（例：左右に倒すレバー）。往復で1回と数える
# 2つの関数の違いは、応力振幅 sigma_a（揺れの幅の半分）と、平均応力 sigma_m（揺れの中心）だけ
#
#   a と b は、S-N曲線（応力振幅と、壊れるまでの回数の関係）の係数。材料や試験条件ごとに違い、片振り用と両振り用でも違う
#   代表的な材料の値は、materials.py にまとめてある（出典は解説の6.1節、求め方は6.2節、2つに分ける理由は6.3節）
#     one_way と書いてある値を fatigue_one_way に、two_way と書いてある値を fatigue_two_way に書く。例：ABS樹脂は a=1.9、b=0.15
#   疲労で壊れなくても、応力が大きいと、曲がったまま戻らなくなることがある。S が、材料ごとの目標以上かも確かめる（解説の4.5節）
#   根元の角の応力集中を見込むときは、a を切欠き係数（1 より大きい値）で割って小さくする

def fatigue_one_way(a, b, N, S_f):
    figure = """
    疲労破壊（片振り：押すたびに、応力が 0 と sigma の間を往復する）
    sigma |  +--+  +--+  +--+
          |  |  |  |  |  |  |
        0 |--+  +--+  +--+  +--> 回数 N
    sigma_a = sigma/2 （応力振幅）
    sigma_m = sigma/2 （平均応力）
    sigma_w = a*sigma_B / N^b （S-N曲線。両振りで、N 回で壊れる応力振幅）
    1/S_f = sigma_a/sigma_w + sigma_m/sigma_B （修正Goodman。S_f が必要な値以上なら OK）
    sigma_N = 2*sigma_w*sigma_B / (sigma_w + sigma_B) （ちょうど N 回で壊れる応力。S_f = sigma_N/sigma になる）
    """
    sigma_a = sigma/2                                                    # 応力振幅
    sigma_m = sigma/2                                                    # 平均応力
    equations = [sympy.Eq(sigma_w, a*strength/N**b),                     # S-N曲線
                 sympy.Eq(1/S_f, sigma_a/sigma_w + sigma_m/strength)]    # 修正Goodmanの式
    sigma_N = 2*sigma_w*strength/(sigma_w + strength)                    # ちょうど N 回で壊れる応力（結果の表に出すだけで、連立方程式には使わない）
    variables = {"a": a, "b": b, "N": N, "sigma_a": sigma_a, "sigma_m": sigma_m, "sigma_w": sigma_w, "sigma_N": sigma_N, "S_f": S_f}
    return figure, equations, variables, fatigue_one_way


def fatigue_two_way(a, b, N, S_f):
    figure = """
    疲労破壊（両振り：反対側にも同じだけ押し、応力が sigma と -sigma の間を往復する）
     sigma |  +--+  +--+  +--+
         0 |  |  |  |  |  |  |
    -sigma |--+  +--+  +--+  +--> 回数 N
    sigma_a = sigma （応力振幅）
    sigma_m = 0 （平均応力）
    sigma_w = a*sigma_B / N^b （S-N曲線。両振りで、N 回で壊れる応力振幅）
    1/S_f = sigma_a/sigma_w + sigma_m/sigma_B （修正Goodman。S_f が必要な値以上なら OK）
    sigma_N = sigma_w （ちょうど N 回で壊れる応力。S_f = sigma_N/sigma になる）
    """
    sigma_a = sigma                                                      # 応力振幅
    sigma_m = 0                                                          # 平均応力
    equations = [sympy.Eq(sigma_w, a*strength/N**b),                     # S-N曲線
                 sympy.Eq(1/S_f, sigma_a/sigma_w + sigma_m/strength)]    # 修正Goodmanの式
    sigma_N = sigma_w                                                    # ちょうど N 回で壊れる応力（結果の表に出すだけで、連立方程式には使わない）
    variables = {"a": a, "b": b, "N": N, "sigma_a": sigma_a, "sigma_m": sigma_m, "sigma_w": sigma_w, "sigma_N": sigma_N, "S_f": S_f}
    return figure, equations, variables, fatigue_two_way


def breaking_amplitude(a, b, N, sigma_B, mean_ratio):
    """ちょうど N 回で壊れる応力振幅 [MPa] を返す（S-N曲線のグラフに使う。上の2つの関数の式を直すときは、ここも直す）

    mean_ratio：平均応力が、応力振幅の何倍か（片振りは 1、両振りは 0）
    """
    two_way = a*sigma_B/N**b                         # 両振りのとき。S-N曲線の式
    return 1/(1/two_way + mean_ratio/sigma_B)        # 修正Goodmanの式で S_f を 1 にして、応力振幅について解いたもの


def breaking_count(values):
    """壊れるまでの回数 [回] を返す（判定に使う。上の2つの関数の式を直すときは、ここも直す。values：結果の表の「値」の列）"""
    two_way = values["sigma_a"]/(1 - values["sigma_m"]/values["sigma_B"])        # 修正Goodmanの式で S_f を 1 にして、sigma_w について解いたもの
    return (values["a"]*values["sigma_B"]/two_way)**(1/values["b"])              # S-N曲線の式を、N について解いたもの
