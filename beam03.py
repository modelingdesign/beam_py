"""梁の計算（SymPy で式を立てて解き、結果を pandas の表にする。疲労破壊も計算する）

断面、梁、応力、疲労を1つずつ選び、分かっている値には数値を、知りたい値には unknown1、unknown2、unknown3 を書く。
unknown の数は、部品の数より1つ少なくする（断面と梁だけなら1つ、応力も書くなら2つ、疲労も書くなら3つ）。

使い方1：決まった寸法の安全率を知りたいとき（S は一発破壊、S_f は N 回押したときの疲労破壊に対する安全率）
    solve_beam(
        rectangle(w=5, h=0.7),
        fixed_free(E=2300, l=15, delta=2, F=unknown1),
        bending_stress(sigma_B=45, S=unknown2),
        fatigue(a=1.9, b=0.15, N=1e6, S_f=unknown3),
    )
使い方2：壊れるまでの回数を知りたいとき（使い方1の疲労の行を、次のように変える）
        fatigue(a=1.9, b=0.15, N=unknown3, S_f=1),
使い方3：100万回押しても、疲労破壊に対する安全率が 1.5 になる寸法を知りたいとき
    solve_beam(
        rectangle(w=5, h=unknown1),
        fixed_free(E=2300, l=15, delta=2, F=unknown2),
        bending_stress(sigma_B=45, S=unknown3),
        fatigue(a=1.9, b=0.15, N=1e6, S_f=1.5),
    )
変数は省略せずに全部書く。要らない部品は、その行を書かない（疲労を書くときは、応力も書く）。

断面：rectangle（長方形）、hollow_rectangle（中空長方形）、circle（円形）、hollow_circle（中空円形）
梁　：fixed_free（片持ち梁）、fixed_fixed（両端固定梁）、supported_supported（両端単純支持梁）
応力：bending_stress（曲げ応力と、一発破壊に対する安全率）
疲労：fatigue（疲労破壊に対する安全率と、壊れるまでの回数）
"""
import pandas   # 結果を表にするライブラリ
import sympy    # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける

pandas.options.display.float_format = "{:.4g}".format      # 表の数値を、有効数字4桁で表示する
pandas.options.display.unicode.east_asian_width = True     # 日本語があっても、表の列をそろえる



# ======== 変数 ========
# これから求める変数。どれもプラスの値なので、「10 の何乗」の形で用意する（0 やマイナスにならず、答えが見つかりやすい）
unknown1 = 10**sympy.Symbol("log10_unknown1")      # 知りたい値の1つ目。数値の代わりに書く
unknown2 = 10**sympy.Symbol("log10_unknown2")      # 知りたい値の2つ目
unknown3 = 10**sympy.Symbol("log10_unknown3")      # 知りたい値の3つ目
I = 10**sympy.Symbol("log10_I")                    # 断面二次モーメント（ここから下は、部品の式どうしをつなぐ変数）
Z = 10**sympy.Symbol("log10_Z")                    # 断面係数
M = 10**sympy.Symbol("log10_M")                    # 曲げモーメントの最大値
sigma = 10**sympy.Symbol("log10_sigma")            # 曲げ応力の最大値
strength = 10**sympy.Symbol("log10_strength")      # 引張強さ（応力の部品に書いた sigma_B を、疲労の部品でも使うための変数）
sigma_w = 10**sympy.Symbol("log10_sigma_w")        # N 回で壊れる応力振幅（平均応力が 0 のとき）

# 変数の説明を {変数名: [単位, 意味]} の形でまとめた辞書。結果を表示するときに使う
VARIABLE_INFO = {
    "w":       ["[mm]",   "断面の幅"],
    "h":       ["[mm]",   "断面の高さ"],
    "w_in":    ["[mm]",   "内側（穴）の幅"],
    "h_in":    ["[mm]",   "内側（穴）の高さ"],
    "d":       ["[mm]",   "断面の直径"],
    "d_in":    ["[mm]",   "内側（穴）の直径"],
    "I":       ["[mm^4]", "断面二次モーメント"],
    "Z":       ["[mm^3]", "断面係数"],
    "E":       ["[MPa]",  "弾性率"],
    "l":       ["[mm]",   "梁の長さ"],
    "delta":   ["[mm]",   "押した所のたわみ"],
    "F":       ["[N]",    "押す力"],
    "M":       ["[N*mm]", "曲げモーメントの最大値"],
    "sigma":   ["[MPa]",  "曲げ応力の最大値"],
    "sigma_B": ["[MPa]",  "引張強さ"],
    "S":       ["[-]",    "一発破壊に対する安全率"],
    "a":       ["[-]",    "S-N曲線の係数"],
    "b":       ["[-]",    "S-N曲線の指数"],
    "N":       ["[回]",   "押す回数"],
    "sigma_w": ["[MPa]",  "N 回で壊れる応力振幅"],
    "S_f":     ["[-]",    "疲労破壊に対する安全率"],
}



# ======== 断面 ========
# 断面、梁、応力、疲労の関数は、どれも「模式図、式、変数」の3つを返す
#   引数      ：数値か unknown1、unknown2、unknown3 を書く。書き忘れや書き間違いがあれば、Python がエラーを出して止める。
#   figure    ：模式図と、画面に出す式。引用符3つで囲んだ所が、改行を含む1つの文字列になる。
#   equations ：計算に使う式のリスト。sympy.Eq(左辺, 右辺) が「左辺 = 右辺」を表す。直すときは figure の式も直す。
#   variables ：その部品で使う変数を、結果に並べたい順番でまとめた辞書。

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



# ======== 梁 ========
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



# ======== 解く ========
def solve_equations(equations):
    """連立方程式を数値で解き、それぞれの変数が「10 の何乗」かを辞書で返す"""
    symbols = set()                                              # 求める変数を入れる集合（同じ変数は1つにまとまる）
    zero_equations = []                                          # 「○ = 0」の形に直した式を入れるリスト
    for equation in equations:                                   # 式を1本ずつ取り出して
        symbols.update(equation.free_symbols)                    # 式に残っている変数を集める
        zero_equations.append(sympy.log(equation.lhs/equation.rhs))   # 左辺と右辺が同じなら、log(1) = 0 になる
    if len(symbols) != len(equations):                           # 式と同じ数だけしか、変数は求められない
        raise ValueError(f"式が {len(equations)} 本で、求める変数が {len(symbols)} 個です。同じ数になるように、unknown の数を見直してください")
    start_powers = [0]*len(symbols)                              # 探し始める値。全部 10 の 0 乗（＝ 1）から始める
    try:
        return sympy.nsolve(zero_equations, list(symbols), start_powers, dict=True)[0]   # dict=True：答えを辞書で受け取る
    except Exception:                                            # 答えが見つからなければ止める（from None：元の英語のエラーは出さない）
        raise ValueError("答えが見つかりません。0 や実現できない数値が無いか、unknown にする変数がそれでよいかを見直してください") from None


def solve_beam(*parts, show_figure=True):                        # *parts：いくつ渡しても、まとめて parts に入る
    """部品（断面、梁、応力、疲労）の式を、連立方程式として解く。結果の表を返す（show_figure=False なら模式図を表示しない）"""
    # 1. 部品の「模式図、式、変数」を取り出して、1つにまとめる
    equations = []                                               # 全部の式を入れるリスト
    variables = {}                                               # 全部の変数を入れる辞書
    for figure, part_equations, part_variables in parts:         # 部品を1つずつ取り出す
        equations.extend(part_equations)                         # 式を後ろに足す
        variables.update(part_variables)                         # 変数を後ろに足す
        if show_figure:
            print(figure)

    # 2. 連立方程式を解く
    solved = solve_equations(equations)

    # 3. 結果を、1行に1変数の表にする
    table = pandas.DataFrame(columns=["値", "単位", "意味"])     # 空の表
    answer_names = []                                            # 答えの変数名を入れるリスト（例：["F", "S"]）
    for variable_name, value in variables.items():               # 変数名と値を1組ずつ取り出す
        number = float(sympy.sympify(value).subs(solved))        # unknown1 や I を、求めた数値に置き換える（sympify：SymPy の数に直す）
        table.loc[variable_name] = [number] + VARIABLE_INFO[variable_name]   # [値, 単位, 意味] の1行を、表に足す
        if "unknown" in str(value):                              # unknown を書いた変数なら、名前を控えておく
            answer_names.append(variable_name)

    # 4. 表示する
    print(table)
    print("\n" + "="*60 + "\n【答え】")
    print(table.loc[answer_names])                               # 答えの行だけを取り出す
    print("="*60 + "\n")
    return table                                                 # result = solve_beam(…) とすれば、result.loc["F", "値"] で数値を取り出せる



# ======== 使用例（このファイルを直接実行したときだけ動く）========
if __name__ == "__main__":
    # 使い方1：長方形断面の片持ち梁で、押す力 F と、一発破壊と疲労破壊に対する安全率 S と S_f を求める（材料はABS樹脂）
    solve_beam(
        rectangle(w=5, h=0.7),
        fixed_free(E=2300, l=15, delta=2, F=unknown1),
        bending_stress(sigma_B=45, S=unknown2),
        fatigue(a=1.9, b=0.15, N=1e6, S_f=unknown3),
    )

    # 使い方2：同じ梁が、何回で壊れるかを求める（ちょうど壊れるので、S_f は 1）
    solve_beam(
        rectangle(w=5, h=0.7),
        fixed_free(E=2300, l=15, delta=2, F=unknown1),
        bending_stress(sigma_B=45, S=unknown2),
        fatigue(a=1.9, b=0.15, N=unknown3, S_f=1),
        show_figure=False,
    )

    # 使い方3：100万回押しても、疲労破壊に対する安全率が 1.5 になる断面の高さ h を求める
    solve_beam(
        rectangle(w=5, h=unknown1),
        fixed_free(E=2300, l=15, delta=2, F=unknown2),
        bending_stress(sigma_B=45, S=unknown3),
        fatigue(a=1.9, b=0.15, N=1e6, S_f=1.5),
        show_figure=False,
    )
