"""断面の関数（長方形、円形、三角形などの基本の形と、T字形やI字形などの、板を組み合わせた形）"""
import sympy                                   # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from tawami.variables import h_w, w_f, A, e    # 縦の板の高さ、横の板の幅、断面積、中立軸から遠い方の端までの距離
from tawami.variables import I, Z              # 断面二次モーメントと、断面係数


# 断面、梁、応力、疲労の関数は、どれも「模式図、式、変数、関数自身」の4つを返す
#   引数      ：数値か、unknown1 から unknown4 までを書く。書き忘れや書き間違いがあれば、Python がエラーを出して止める。
#   figure    ：模式図と、画面に出す式。引用符3つで囲んだ所が、改行を含む1つの文字列になる。
#   equations ：計算に使う式のリスト。sympy.Eq(左辺, 右辺) が「左辺 = 右辺」を表す。直すときは figure の式も直す。
#   variables ：その関数で使う変数を、結果に並べたい順番でまとめた辞書。
#   4つ目     ：その関数自身（例：rectangle）。値を1つだけ変えて計算し直すときに、もう一度呼ぶために使う（solver.py の change_values）。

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
    return figure, equations, variables, rectangle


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
    return figure, equations, variables, hollow_rectangle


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
    return figure, equations, variables, circle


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
    return figure, equations, variables, hollow_circle


def ellipse(w, h):
    figure = """
    楕円形断面
      .-------.    ^
    (           )  h
      '-------'    v
    <---- w ---->
    I = pi*w*h^3 / 64
    Z = pi*w*h^2 / 32
    """
    equations = [sympy.Eq(I, sympy.pi*w*h**3/64),
                 sympy.Eq(Z, sympy.pi*w*h**2/32)]
    variables = {"w": w, "h": h, "I": I, "Z": Z}
    return figure, equations, variables, ellipse


def triangle(w, h):
    figure = """
    三角形断面（上下を逆にしても、同じ値になる）
          .        ^
        .   .      h
      .       .    |
    +-----------+  v
    <---- w ---->
    I = w*h^3 / 36
    Z = w*h^2 / 24
    """
    equations = [sympy.Eq(I, w*h**3/36),
                 sympy.Eq(Z, w*h**2/24)]                       # 中立軸から遠い方の端は、とがった方の端（距離は 2*h/3）
    variables = {"w": w, "h": h, "I": I, "Z": Z}
    return figure, equations, variables, triangle


def trapezoid(w, w_narrow, h):
    figure = """
    台形断面（w_narrow < w。上下を逆にしても、同じ値になる）
      <w_narrow>
      +--------+   ^
     .          .  h
    +------------+ v
    <----- w ---->
    e = h*(2*w + w_narrow) / (3*(w + w_narrow))    中立軸から、狭い方の端までの距離
    I = h^3*(w^2 + 4*w*w_narrow + w_narrow^2) / (36*(w + w_narrow))
    Z = I / e
    """
    equations = [sympy.Eq(e, h*(2*w + w_narrow)/(3*(w + w_narrow))),
                 sympy.Eq(I, h**3*(w**2 + 4*w*w_narrow + w_narrow**2)/(36*(w + w_narrow))),
                 sympy.Eq(Z, I/e)]
    variables = {"w": w, "w_narrow": w_narrow, "h": h, "e": e, "I": I, "Z": Z}
    return figure, equations, variables, trapezoid


# ここから下は、板を組み合わせた断面。寸法は、どれも次の4つで表す
#   w  ：全体の幅        h  ：全体の高さ
#   t_f：横の板の厚み    t_w：縦の板の厚み（2枚あるときは、1枚の厚み）

def flat_top_equations(w, h, t_f, t_w_total):
    """平らな板の下に、縦の板を付けた断面（T字形、逆U字形、逆L字形）の式（t_w_total：縦の板の厚みの合計）

    横の板と、縦の板の、2つの長方形に分けて求める。縦の板が、横のどこに付いていても、同じ式になる
    """
    flat_area, wall_area = w*t_f, t_w_total*h_w                                  # 横の板と、縦の板の断面積
    return [sympy.Eq(h, h_w + t_f),                                         # 全体の高さ ＝ 縦の板の高さ ＋ 横の板の厚み
            sympy.Eq(A, flat_area + wall_area),
            sympy.Eq(e, (flat_area*(h_w + t_f/2) + wall_area*h_w/2)/A),     # 下の端から、中立軸までの距離（上の端までより、いつも遠い）
            sympy.Eq(I, w*t_f**3/12 + t_w_total*h_w**3/12 + flat_area*wall_area/A*(h/2)**2),    # それぞれの板の分 ＋ 2つの板の中心が h/2 だけ離れている分
            sympy.Eq(Z, I/e)]


def t_shape(w, h, t_f, t_w):
    figure = """
    T字形断面（平らな板の下に、縦の板が1枚。t_w < w、t_f < h）
    <------ w ------>
    +---------------+  ^  ^
    |               |  |  t_f
    +-----+   +-----+  |  v
          |   |        h
          |   |        |
          +---+        v
          <t_w>
    h_w = h - t_f
    A = w*t_f + t_w*h_w                               横の板 ＋ 縦の板
    e = (w*t_f*(h - t_f/2) + t_w*h_w^2/2) / A         中立軸から、下の端までの距離
    I = w*t_f^3/12 + t_w*h_w^3/12 + (w*t_f)*(t_w*h_w)/A * (h/2)^2
    Z = I / e
    """
    equations = flat_top_equations(w, h, t_f, t_w_total=t_w)
    variables = {"w": w, "h": h, "t_f": t_f, "t_w": t_w, "h_w": h_w, "A": A, "e": e, "I": I, "Z": Z}
    return figure, equations, variables, t_shape


def inverted_u_shape(w, h, t_f, t_w):
    figure = """
    逆U字形断面（平らな板の下の両端に、縦の板が1枚ずつ。2*t_w < w、t_f < h）
    <------ w ------>
    +---------------+  ^  ^
    |               |  |  t_f
    |   +-------+   |  |  v
    |   |       |   |  h
    |   |       |   |  |
    +---+       +---+  v
    <t_w>       <t_w>
    h_w = h - t_f
    A = w*t_f + 2*t_w*h_w                               横の板 ＋ 縦の板
    e = (w*t_f*(h - t_f/2) + 2*t_w*h_w^2/2) / A         中立軸から、下の端までの距離
    I = w*t_f^3/12 + 2*t_w*h_w^3/12 + (w*t_f)*(2*t_w*h_w)/A * (h/2)^2
    Z = I / e
    """
    equations = flat_top_equations(w, h, t_f, t_w_total=2*t_w)
    variables = {"w": w, "h": h, "t_f": t_f, "t_w": t_w, "h_w": h_w, "A": A, "e": e, "I": I, "Z": Z}
    return figure, equations, variables, inverted_u_shape


def inverted_l_shape(w, h, t_f, t_w):
    figure = """
    逆L字形断面（平らな板の下の片方の端に、縦の板が1枚。t_w < w、t_f < h）
    <------ w ------>
    +---------------+  ^  ^
    |               |  |  t_f
    |   +-----------+  |  v
    |   |              h
    |   |              |
    +---+              v
    <t_w>
    h_w = h - t_f
    A = w*t_f + t_w*h_w                               横の板 ＋ 縦の板
    e = (w*t_f*(h - t_f/2) + t_w*h_w^2/2) / A         中立軸から、下の端までの距離
    I = w*t_f^3/12 + t_w*h_w^3/12 + (w*t_f)*(t_w*h_w)/A * (h/2)^2
    Z = I / e
    （横に動かないように、ほかの部品で支えているときの式。支えが無いと、斜めに曲がって、応力がこの計算より大きくなる。解説の2.4節）
    """
    equations = flat_top_equations(w, h, t_f, t_w_total=t_w)
    variables = {"w": w, "h": h, "t_f": t_f, "t_w": t_w, "h_w": h_w, "A": A, "e": e, "I": I, "Z": Z}
    return figure, equations, variables, inverted_l_shape


def i_shape(w, h, t_f, t_w):
    figure = """
    I字形断面（上と下の横の板を、真ん中の縦の板でつなぐ。t_w < w、2*t_f < h）
    <------ w ------>
    +---------------+  ^  ^
    |               |  |  t_f
    +-----+   +-----+  |  v
          |   |        h
    +-----+   +-----+  |  ^
    |               |  |  t_f
    +---------------+  v  v
          <t_w>
    h_w = h - 2*t_f
    I = (w*h^3 - (w - t_w)*h_w^3) / 12
    Z = I / (h/2)
    """
    equations = [sympy.Eq(h, h_w + 2*t_f),                                  # 全体の高さ ＝ 縦の板の高さ ＋ 横の板2枚の厚み
                 sympy.Eq(I, t_w*h_w**3/12 + 2*(w*t_f**3/12 + w*t_f*((h_w + t_f)/2)**2)),    # 縦の板 ＋ 横の板2枚（上の式を、引き算が無い形に直したもの）
                 sympy.Eq(Z, I/(h/2))]
    variables = {"w": w, "h": h, "t_f": t_f, "t_w": t_w, "h_w": h_w, "I": I, "Z": Z}
    return figure, equations, variables, i_shape


def h_shape(w, h, t_f, t_w):
    figure = """
    H字形断面（両端の縦の板を、真ん中の横の板でつなぐ。2*t_w < w、t_f < h）
    <------ w ------>
    +---+       +---+  ^
    |   |       |   |  |
    |   +-------+   |  |  ^
    |               |  h  t_f
    |   +-------+   |  |  v
    |   |       |   |  |
    +---+       +---+  v
    <t_w>       <t_w>
    w_f = w - 2*t_w
    I = (2*t_w*h^3 + w_f*t_f^3) / 12
    Z = I / (h/2)
    """
    equations = [sympy.Eq(w, w_f + 2*t_w),                                  # 全体の幅 ＝ 横の板の幅 ＋ 縦の板2枚の厚み
                 sympy.Eq(I, (2*t_w*h**3 + w_f*t_f**3)/12),                 # 縦の板2枚 ＋ 横の板
                 sympy.Eq(Z, I/(h/2))]
    variables = {"w": w, "h": h, "t_f": t_f, "t_w": t_w, "w_f": w_f, "I": I, "Z": Z}
    return figure, equations, variables, h_shape


def c_shape(w, h, t_f, t_w):
    figure = """
    コの字形断面（上と下の横の板を、片方の端の縦の板でつなぐ。t_w < w、2*t_f < h）
    <------ w ------>
    +---------------+  ^  ^
    |               |  |  t_f
    |   +-----------+  |  v
    |   |              h
    |   +-----------+  |  ^
    |               |  |  t_f
    +---------------+  v  v
    <t_w>
    h_w = h - 2*t_f
    I = (w*h^3 - (w - t_w)*h_w^3) / 12
    Z = I / (h/2)
    （ねじれないように、ほかの部品で支えているときの式。解説の2.4節）
    """
    equations = [sympy.Eq(h, h_w + 2*t_f),                                  # I字形と同じ式（縦の板が、横のどこに付いていても、同じ値になる）
                 sympy.Eq(I, t_w*h_w**3/12 + 2*(w*t_f**3/12 + w*t_f*((h_w + t_f)/2)**2)),
                 sympy.Eq(Z, I/(h/2))]
    variables = {"w": w, "h": h, "t_f": t_f, "t_w": t_w, "h_w": h_w, "I": I, "Z": Z}
    return figure, equations, variables, c_shape
