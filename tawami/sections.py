"""断面の関数（長方形、中空長方形、円形、中空円形）"""
import sympy                       # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from tawami.variables import I, Z  # 断面二次モーメントと、断面係数


# 断面、梁、応力、疲労の関数は、どれも「模式図、式、変数」の3つを返す
#   引数      ：数値か unknown1、unknown2、unknown3 を書く。書き忘れや書き間違いがあれば、Python がエラーを出して止める。
#   figure    ：模式図と、画面に出す式。引用符3つで囲んだ所が、改行を含む1つの文字列になる。
#   equations ：計算に使う式のリスト。sympy.Eq(左辺, 右辺) が「左辺 = 右辺」を表す。直すときは figure の式も直す。
#   variables ：その関数で使う変数を、結果に並べたい順番でまとめた辞書。

def rectangle(w, h):
    figure = """
    長方形断面
    +-----------+  ^
    |           |  h
    +-----------+  v
    <---- w ---->
    I = w*h^3 / 12
    Z = w*h^2 / 6
    """
    equations = [sympy.Eq(I, w*h**3/12),                       # 断面二次モーメント
                 sympy.Eq(Z, w*h**2/6)]                        # 断面係数
    variables = {"w": w, "h": h, "I": I, "Z": Z}
    return figure, equations, variables


def hollow_rectangle(w, h, w_in, h_in):
    figure = """
    中空長方形断面（穴は真ん中。w_in < w、h_in < h）
    +---------------+  ^
    |  +---------+  |  |   ^
    |  |<-w_in-->|  |  h  h_in
    |  +---------+  |  |   v
    +---------------+  v
    <------ w ------>
    I = (w*h^3 - w_in*h_in^3) / 12
    Z = I / (h/2)
    """
    equations = [sympy.Eq(I + w_in*h_in**3/12, w*h**3/12),     # 中空 ＋ 内側 ＝ 外側（引き算が無いほうが、数値で解きやすい）
                 sympy.Eq(Z, I/(h/2))]                         # 図心から一番遠い、上と下の端までの距離が h/2
    variables = {"w": w, "h": h, "w_in": w_in, "h_in": h_in, "I": I, "Z": Z}
    return figure, equations, variables


def circle(d):
    figure = """
    円形断面
      .-----.    ^
    (         )  d
      '-----'    v
    I = pi*d^4 / 64
    Z = pi*d^3 / 32
    """
    equations = [sympy.Eq(I, sympy.pi*d**4/64),                # sympy.pi は円周率
                 sympy.Eq(Z, sympy.pi*d**3/32)]
    variables = {"d": d, "I": I, "Z": Z}
    return figure, equations, variables


def hollow_circle(d, d_in):
    figure = """
    中空円形断面（穴は真ん中。d_in < d）
      .-------.     ^
    (   .---.   )   |   ^
    (  (     )  )   d  d_in
    (   '---'   )   |   v
      '-------'     v
    I = pi*(d^4 - d_in^4) / 64
    Z = I / (d/2)
    """
    equations = [sympy.Eq(I + sympy.pi*d_in**4/64, sympy.pi*d**4/64),   # 中空 ＋ 内側 ＝ 外側
                 sympy.Eq(Z, I/(d/2))]                         # 図心から一番遠い、上と下の端までの距離が d/2
    variables = {"d": d, "d_in": d_in, "I": I, "Z": Z}
    return figure, equations, variables
