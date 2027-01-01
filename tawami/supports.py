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
    （delta が断面の高さの半分を超えると、実際の応力は、この計算より大きくなる。解説の3.4節）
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


def forces_along_beam(support, l, F):
    """梁の位置ごとの、せん断力と曲げモーメントを返す（せん断力図と曲げモーメント図に使う。上の3つの関数の式を直すときは、ここも直す）

    support：支え方の関数（fixed_free など）を、かっこを付けずに渡す
    返す値 ：左端からの位置 [mm]、せん断力 [N]、曲げモーメント [N*mm] の、3つのリスト。同じ順番の値が組になり、間を直線で結ぶと図になる
    向き   ：せん断力は、左側が上に、右側が下にずれる向きをプラスにする。曲げモーメントは、梁の下側が引っ張られる向きをプラスにする
    """
    if support == fixed_free:                                  # 片持ち梁：左端の根元を固定して、右端を押す
        positions = [0, l]
        shear_forces = [F, F]                                  # どこも同じ
        moments = [-F*l, 0]                                    # 根元で最大、押す所で 0（上側が引っ張られるので、マイナス）
    elif support == supported_supported:                       # 両端単純支持梁：中央を押す
        positions = [0, l/2, l/2, l]                           # 中央は、すぐ左と、すぐ右の2つに分ける（せん断力が、中央で急に変わるため）
        shear_forces = [F/2, F/2, -F/2, -F/2]                  # 両端の支えが、F の半分ずつを受け持つ
        moments = [0, F*l/4, F*l/4, 0]                         # 中央で最大、両端で 0
    elif support == fixed_fixed:                               # 両端固定梁：中央を押す
        positions = [0, l/2, l/2, l]
        shear_forces = [F/2, F/2, -F/2, -F/2]                  # 両端の支えが、F の半分ずつを受け持つ
        moments = [-F*l/8, F*l/8, F*l/8, -F*l/8]               # 両端と中央で、同じ大きさになる
    else:                                                      # 上の3つ以外が渡されたら、間違った図を描かないように止める
        raise ValueError("support には、fixed_free、supported_supported、fixed_fixed のどれかを、かっこを付けずに書いてください")
    return positions, shear_forces, moments
