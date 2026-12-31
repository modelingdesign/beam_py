"""梁の支え方の関数（片持ち梁、両端固定梁、両端単純支持梁）"""
import sympy                       # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from tawami.variables import I, M  # 断面二次モーメントと、曲げモーメントの最大値


# 関数の引数と、返す3つの値（模式図、式、変数）の説明は、sections.py の最初に書いてある
# 名前は、左端と右端の支え方を並べたもの（fixed：固定、free：自由、supported：単純支持）

def fixed_free(E, l, delta, F):
    figure = """
    片持ち梁（先端を押す）
    //|              | F
    //|              v
    //|===============  ^
    //|                 | delta
    //|                 v
      |<----- l ----->|
    F = 3*E*I*delta / l^3
    M = F*l
    """
    equations = [sympy.Eq(F, 3*E*I*delta/l**3),                # 押す力とたわみの関係
                 sympy.Eq(M, F*l)]                             # 曲げモーメント（根元で最大）
    variables = {"E": E, "l": l, "delta": delta, "F": F, "M": M}
    return figure, equations, variables


def fixed_fixed(E, l, delta, F):
    figure = """
    両端固定梁（中央を押す）
    //|       | F     |//
    //|       v       |//
    //|===============|//  ^
    //|               |//  | delta
    //|               |//  v
      |<----- l ----->|
    F = 192*E*I*delta / l^3
    M = F*l / 8
    """
    equations = [sympy.Eq(F, 192*E*I*delta/l**3),              # 押す力とたわみの関係
                 sympy.Eq(M, F*l/8)]                           # 曲げモーメント（両端と中央で最大）
    variables = {"E": E, "l": l, "delta": delta, "F": F, "M": M}
    return figure, equations, variables


def supported_supported(E, l, delta, F):
    figure = """
    両端単純支持梁（中央を押す、端が自由に回る）
              | F
              v
      =================  ^
      o               o  | delta
                         v
      |<----- l ----->|
    F = 48*E*I*delta / l^3
    M = F*l / 4
    """
    equations = [sympy.Eq(F, 48*E*I*delta/l**3),               # 押す力とたわみの関係
                 sympy.Eq(M, F*l/4)]                           # 曲げモーメント（中央で最大）
    variables = {"E": E, "l": l, "delta": delta, "F": F, "M": M}
    return figure, equations, variables
