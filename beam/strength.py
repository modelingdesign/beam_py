"""応力と疲労の部品（曲げ応力と、疲労破壊）"""
import sympy                                    # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from beam.variables import Z, M, sigma          # 断面係数、曲げモーメントの最大値、曲げ応力の最大値
from beam.variables import strength, sigma_w    # 引張強さと、N 回で壊れる応力振幅


# 関数の引数と、返す3つの値（模式図、式、変数）の説明は、sections.py の最初に書いてある

# ======== 応力 ========
# 応力と、一発破壊に対する安全率を求める。どの断面と梁にも同じ式が使える

def bending_stress(sigma_B, S):
    figure = """
    曲げ応力（断面の上と下の端で最大）
    <-----|
       <--|
          |-->
          |----->  sigma
    sigma = M / Z
    S = sigma_B / sigma （一発破壊に対する安全率 ＝ 引張強さ / 応力。必要な値以上なら OK）
    """
    equations = [sympy.Eq(sigma, M/Z),                         # 曲げモーメントを応力に直す
                 sympy.Eq(strength, sigma_B),                  # 引張強さを、疲労の部品でも使えるようにする
                 sympy.Eq(S, strength/sigma)]                  # 安全率 ＝ 引張強さ ÷ 応力
    variables = {"sigma": sigma, "sigma_B": sigma_B, "S": S}
    return figure, equations, variables



# ======== 疲労 ========
# N 回押したときの、疲労破壊に対する安全率を求める。S_f=1 と書けば、壊れるまでの回数 N も求められる
#   a と b は、S-N曲線（応力振幅と、壊れるまでの回数の関係）の係数。材料や試験条件ごとに違う
#   代表的な材料の値（公表されている疲労試験の値などから求めた目安。出典は解説の4.3節、求め方は2.8節）
#     ABS樹脂       ：a=1.9,  b=0.15
#     PC/ABS樹脂    ：a=5,    b=0.3
#     ポリアセタール：a=0.9,  b=0.05
#     ポリアミド66  ：a=0.7,  b=0.04 （湿度50[%]で調湿した状態。sigma_B にも、その状態の値を書く）
#     鉄鋼          ：a=1.41, b=0.087
#   根元の角の応力集中を見込むときは、a を切欠き係数（1 より大きい値）で割って小さくする

def fatigue(a, b, N, S_f):
    figure = """
    疲労破壊（押すたびに、応力が 0 と sigma の間を往復する）
    sigma |  +--+  +--+  +--+
          |  |  |  |  |  |  |
        0 |--+  +--+  +--+  +--> 回数 N
    sigma_w = a*sigma_B / N^b （S-N曲線。N 回で壊れる応力振幅）
    1/S_f = (sigma/2)/sigma_w + (sigma/2)/sigma_B （修正Goodman。S_f が必要な値以上なら OK）
    """
    equations = [sympy.Eq(sigma_w, a*strength/N**b),                          # S-N曲線
                 sympy.Eq(1/S_f, (sigma/2)/sigma_w + (sigma/2)/strength)]     # 応力振幅も平均応力も、sigma の半分
    variables = {"a": a, "b": b, "N": N, "sigma_w": sigma_w, "S_f": S_f}
    return figure, equations, variables


def breaking_amplitudes(a, b, N, sigma_B):
    """ちょうど N 回で壊れる応力振幅 [MPa] を、両振り、片振りの順に返す（S-N曲線のグラフに使う。上の fatigue の式を直すときは、ここも直す）"""
    two_way = a*sigma_B/N**b                 # 両振り（平均応力が 0）のとき。S-N曲線の式
    one_way = 1/(1/two_way + 1/sigma_B)      # 片振り（応力が 0 と sigma の間を往復）のとき。修正Goodmanの式で S_f を 1 にして、応力振幅について解いたもの
    return two_way, one_way
