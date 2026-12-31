"""疲労の関数（片振りと両振り）"""
import sympy                                           # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from beam.variables import sigma, strength, sigma_w    # 曲げ応力の最大値、引張強さ、両振りで N 回で壊れる応力振幅


# 関数の引数と、返す3つの値（模式図、式、変数）の説明は、sections.py の最初に書いてある
# N 回くり返したときの、疲労破壊に対する安全率を求める。S_f=1 と書けば、壊れるまでの回数 N も求められる
#   fatigue_one_way（片振り）：片側だけに力をかけて、離す部品（例：押しボタン）
#   fatigue_two_way（両振り）：反対側にも、同じ大きさの力をかける部品（例：左右に倒すレバー）。往復で1回と数える
# 2つの関数の違いは、応力振幅 sigma_a（揺れの幅の半分）と、平均応力 sigma_m（揺れの中心）だけ
#
#   a と b は、S-N曲線（応力振幅と、壊れるまでの回数の関係）の係数。材料や試験条件ごとに違い、片振り用と両振り用でも違う
#   代表的な材料の値（公表されている疲労試験の値などから求めた目安。出典は解説の6.1節、求め方は6.2節、2つに分ける理由は6.3節）
#                                 fatigue_one_way に書く値    fatigue_two_way に書く値
#     ABS樹脂                   ：a=1.9,    b=0.15            a=1.9 *,  b=0.15 *
#     PC/ABS樹脂                ：a=5,      b=0.3             a=4.2,    b=0.26
#     ポリプロピレン            ：a=1.2,    b=0.07            a=1.2,    b=0.06
#     ポリアセタール            ：a=0.9,    b=0.05            a=0.9,    b=0.05
#     ポリアミド66              ：a=0.7 *,  b=0.04 *          a=0.7,    b=0.04    （湿度50[%]で調湿した状態。sigma_B にも、その状態の値を書く）
#     SUS430                    ：a=3.5,    b=0.11            a=1.1,    b=0.04
#     SUS304L（板）             ：a=0.88 *, b=0.077 *         a=0.88,   b=0.077   （sigma_B=585 の軟らかい板の値）
#     SUS304L（冷間引抜き棒）   ：a=1.8,    b=0.082           a=0.9,    b=0.053   （sigma_B=691 の硬い棒の値）
#     A5052-H34（アルミの板）   ：a=1.4 *,  b=0.07 *          a=1.4,    b=0.07
#     A6063-T6、A6005C-T5       ：a=10,     b=0.23            a=2.5,    b=0.13    （アルミの押出形材によく使われる合金）
#     A6061-T6（アルミ）        ：a=4.8,    b=0.16            a=1.8,    b=0.1
#     鉄鋼                      ：a=1.41 *, b=0.087 *         a=1.41,   b=0.087
#   * は、その力のかかり方の試験の値が見つからなかったので、もう一方の値で代用したもの
#   金属は、最大応力が耐力（引っ張ったときに変形が残り始める応力）より小さいことも確かめる（解説の6.1節）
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
    """
    sigma_a = sigma/2                                                    # 応力振幅
    sigma_m = sigma/2                                                    # 平均応力
    equations = [sympy.Eq(sigma_w, a*strength/N**b),                     # S-N曲線
                 sympy.Eq(1/S_f, sigma_a/sigma_w + sigma_m/strength)]    # 修正Goodmanの式
    variables = {"a": a, "b": b, "N": N, "sigma_a": sigma_a, "sigma_m": sigma_m, "sigma_w": sigma_w, "S_f": S_f}
    return figure, equations, variables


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
    """
    sigma_a = sigma                                                      # 応力振幅
    sigma_m = 0                                                          # 平均応力
    equations = [sympy.Eq(sigma_w, a*strength/N**b),                     # S-N曲線
                 sympy.Eq(1/S_f, sigma_a/sigma_w + sigma_m/strength)]    # 修正Goodmanの式
    variables = {"a": a, "b": b, "N": N, "sigma_a": sigma_a, "sigma_m": sigma_m, "sigma_w": sigma_w, "S_f": S_f}
    return figure, equations, variables


def breaking_amplitude(a, b, N, sigma_B, mean_ratio):
    """ちょうど N 回で壊れる応力振幅 [MPa] を返す（S-N曲線のグラフに使う。上の2つの関数の式を直すときは、ここも直す）

    mean_ratio：平均応力が、応力振幅の何倍か（片振りは 1、両振りは 0）
    """
    two_way = a*sigma_B/N**b                         # 両振りのとき。S-N曲線の式
    return 1/(1/two_way + mean_ratio/sigma_B)        # 修正Goodmanの式で S_f を 1 にして、応力振幅について解いたもの
