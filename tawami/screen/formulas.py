r"""操作画面に出す数式と、その説明

計算は tawami/sections.py などで行い、ここには、同じ式を、画面で読みやすい形に書く。
計算の式を直すときは、ここも直す。合っているかは、tests/test_formulas.py が確かめる。

数式は、TeX（テフ）という、数式を文字で書く形式を使う。
  \dfrac{A}{B}：大きめの分数（A が上、B が下）、^3：3乗、\pi：円周率、\times：×
  <w> ：変数 w が入る所。記号の w か、計算に使った数値に置き換えて、画面に出す
  *   ：掛け算。記号の式では省き（wh）、数値の式では × にする（5×0.7）
"""
import tawami                                 # 断面、支え方、疲労の関数
from tawami.variables import VARIABLE_INFO    # 変数の単位と意味
from tawami.advice import ADJUSTED_ORDER      # 「求める」を選べる変数（安全率を除く）
from tawami.texts import number_text, unit_text    # 数値と単位を、読みやすい文字にする関数

# 2つの断面で、同じになる式：縦の板が、横のどこに付いていても、式は変わらない
ONE_WALL_FORMULAS = [                          # T字形と逆L字形：平らな板の下に、縦の板が1枚
    ["h_w", "<h> - <t_f>"],
    ["A", "<w> * <t_f> + <t_w> * <h_w>"],
    ["e", r"\dfrac{<w> * <t_f> * (<h> - <t_f>/2) + <t_w> * <h_w>^2/2}{<A>}"],
    ["I", r"\dfrac{<w> * <t_f>^3 + <t_w> * <h_w>^3}{12} + \dfrac{<w> * <t_f> * <t_w> * <h_w> * <h>^2}{4 * <A>}"],
    ["Z", r"\dfrac{<I>}{<e>}"],
]
TWO_FLATS_FORMULAS = [                         # I字形とコの字形：上と下に横の板があり、縦の板が1枚
    ["h_w", "<h> - 2 * <t_f>"],
    ["I", r"\dfrac{<w> * <h>^3 - (<w> - <t_w>) * <h_w>^3}{12}"],
    ["Z", r"\dfrac{<I>}{<h>/2}"],
]

# 1. 断面の形：{断面の関数: [[求める変数, 式の右辺], …]}（計算する順に並べる）
SECTION_FORMULAS = {
    tawami.rectangle: [["I", r"\dfrac{<w> * <h>^3}{12}"], ["Z", r"\dfrac{<w> * <h>^2}{6}"]],
    tawami.hollow_rectangle: [["I", r"\dfrac{<w> * <h>^3 - <w_in> * <h_in>^3}{12}"], ["Z", r"\dfrac{<I>}{<h>/2}"]],
    tawami.circle: [["I", r"\dfrac{\pi * <d>^4}{64}"], ["Z", r"\dfrac{\pi * <d>^3}{32}"]],
    tawami.hollow_circle: [["I", r"\dfrac{\pi * (<d>^4 - <d_in>^4)}{64}"], ["Z", r"\dfrac{<I>}{<d>/2}"]],
    tawami.ellipse: [["I", r"\dfrac{\pi * <w> * <h>^3}{64}"], ["Z", r"\dfrac{\pi * <w> * <h>^2}{32}"]],
    tawami.triangle: [["I", r"\dfrac{<w> * <h>^3}{36}"], ["Z", r"\dfrac{<w> * <h>^2}{24}"]],
    tawami.trapezoid: [
        ["e", r"\dfrac{<h> * (2 * <w> + <w_narrow>)}{3 * (<w> + <w_narrow>)}"],
        ["I", r"\dfrac{<h>^3 * (<w>^2 + 4 * <w> * <w_narrow> + <w_narrow>^2)}{36 * (<w> + <w_narrow>)}"],
        ["Z", r"\dfrac{<I>}{<e>}"],
    ],
    # 板を組み合わせた断面
    tawami.t_shape: ONE_WALL_FORMULAS,
    tawami.inverted_u_shape: [
        ["h_w", "<h> - <t_f>"],
        ["A", "<w> * <t_f> + 2 * <t_w> * <h_w>"],
        ["e", r"\dfrac{<w> * <t_f> * (<h> - <t_f>/2) + <t_w> * <h_w>^2}{<A>}"],
        ["I", r"\dfrac{<w> * <t_f>^3 + 2 * <t_w> * <h_w>^3}{12} + \dfrac{<w> * <t_f> * <t_w> * <h_w> * <h>^2}{2 * <A>}"],
        ["Z", r"\dfrac{<I>}{<e>}"],
    ],
    tawami.inverted_l_shape: ONE_WALL_FORMULAS,
    tawami.i_shape: TWO_FLATS_FORMULAS,
    tawami.h_shape: [
        ["w_f", "<w> - 2 * <t_w>"],
        ["I", r"\dfrac{2 * <t_w> * <h>^3 + <w_f> * <t_f>^3}{12}"],
        ["Z", r"\dfrac{<I>}{<h>/2}"],
    ],
    tawami.c_shape: TWO_FLATS_FORMULAS,
}

# 2. 支え方と、力：{支え方の関数: {求める変数: 式の右辺}}（たわみを求めるときは delta の式を、それ以外のときは F の式を出す）
SUPPORT_FORMULAS = {
    tawami.fixed_free: {
        "F": r"\dfrac{3 * <E> * <I> * <delta>}{<l>^3}", "delta": r"\dfrac{<F> * <l>^3}{3 * <E> * <I>}", "M": r"<F> * <l>",
    },
    tawami.supported_supported: {
        "F": r"\dfrac{48 * <E> * <I> * <delta>}{<l>^3}", "delta": r"\dfrac{<F> * <l>^3}{48 * <E> * <I>}", "M": r"\dfrac{<F> * <l>}{4}",
    },
    tawami.fixed_fixed: {
        "F": r"\dfrac{192 * <E> * <I> * <delta>}{<l>^3}", "delta": r"\dfrac{<F> * <l>^3}{192 * <E> * <I>}", "M": r"\dfrac{<F> * <l>}{8}",
    },
    tawami.fixed_free_distributed: {
        "F": r"\dfrac{8 * <E> * <I> * <delta>}{<l>^3}", "delta": r"\dfrac{<F> * <l>^3}{8 * <E> * <I>}", "M": r"\dfrac{<F> * <l>}{2}",
    },
    tawami.supported_supported_distributed: {
        "F": r"\dfrac{384 * <E> * <I> * <delta>}{5 * <l>^3}", "delta": r"\dfrac{5 * <F> * <l>^3}{384 * <E> * <I>}", "M": r"\dfrac{<F> * <l>}{8}",
    },
    tawami.fixed_fixed_distributed: {
        "F": r"\dfrac{384 * <E> * <I> * <delta>}{<l>^3}", "delta": r"\dfrac{<F> * <l>^3}{384 * <E> * <I>}", "M": r"\dfrac{<F> * <l>}{12}",
    },
}

# 3. 一発破壊：1回だけ力をかけたときの応力と、安全率
STRENGTH_FORMULAS = [["sigma", r"\dfrac{<M>}{<Z>}"], ["S", r"\dfrac{<sigma_B>}{<sigma>}"]]

# 4. 疲労破壊：{疲労の関数: [[求める変数, 式の右辺], …]}
FATIGUE_FORMULAS = {
    tawami.fatigue_one_way: [
        ["sigma_w", r"\dfrac{<a> * <sigma_B>}{<N>^{<b>}}"],
        ["sigma_N", r"\dfrac{2 * <sigma_w> * <sigma_B>}{<sigma_w> + <sigma_B>}"],
        ["S_f", r"\dfrac{<sigma_N>}{<sigma>}"],
    ],
    tawami.fatigue_two_way: [
        ["sigma_w", r"\dfrac{<a> * <sigma_B>}{<N>^{<b>}}"],
        ["sigma_N", r"<sigma_w>"],
        ["S_f", r"\dfrac{<sigma_N>}{<sigma>}"],
    ],
}

# 名前の付いている式：{求める変数: 式の名前}（ここに無い変数は、変数の意味を、式の見出しにする）
FORMULA_NAMES = {
    "sigma_w": "S-N曲線の式",
    "sigma_N": "修正グッドマンの式",
}

# 求める変数の、やさしい説明（1 から 4 は、画面のまとまりの番号）
EXPLANATIONS = {
    "h_w": "横の板の厚みを除いた高さ",
    "w_f": "縦の板の厚みを除いた幅",
    "A": "横の板と、縦の板の合計",
    "e": "中立軸は、曲げても伸び縮みしない所",
    "I": "大きいほど、曲がりにくい",
    "Z": "大きいほど、応力が小さくなる",
    "F": "δ だけたわませるのに必要な力（I は 1 の値）",
    "delta": "F の力をかけたときに、たわむ量（I は 1 の値）",
    "M": "梁を曲げようとする力の大きさ",
    "sigma": "断面の上と下の端に働く力の強さ（M は 2、Z は 1 の値）",
    "S": "1 未満なら、1回で壊れる",
    "sigma_w": "反対側にも力をかけるとき、N 回で壊れる応力（a、b は材料の欄の値）",
    "sigma_N": "上の値を、選んだ力のかけ方に合わせて直した、N 回で壊れる応力",
    "S_f": "1 未満なら、N 回までに壊れる",
}

# 形ごとの注意（{断面の関数: 説明}）
THIN_PLATE_NOTE = "薄い板は、計算より先に、波打つように曲がって壊れることがあります。板の、端が支えられていない部分の長さは、厚みの6倍（金属は13倍）までを目安にしてください。"
SECTION_NOTES = {
    tawami.t_shape: THIN_PLATE_NOTE,
    tawami.inverted_u_shape: THIN_PLATE_NOTE,
    tawami.inverted_l_shape: f"**横に動かないように、ほかの部品で支えているときの計算です。** 支えが無いと、真下に押しても斜めに曲がり、同じ力でも、応力が最大で約1.4倍になります。<br>{THIN_PLATE_NOTE}",
    tawami.i_shape: THIN_PLATE_NOTE,
    tawami.h_shape: THIN_PLATE_NOTE,
    tawami.c_shape: f"**ねじれないように、ほかの部品で支えているときの計算です。** 支えが無いと、真ん中を押しても、ねじれます。<br>{THIN_PLATE_NOTE}",
}

# 全体に力をかける梁の注意
DISTRIBUTED_NOTE = "$F$ は、全体にかかる力の合計です。$\\delta$ は、一番たわむ所（片持ち梁は先端、ほかは中央）のたわみです。<br>力が決まっているときは、1か所を押す方が、応力もたわみも大きくなります。たわみが決まっているときは、片持ち梁と両端固定梁では逆に、全体に力をかける方が、応力が大きくなります。"
SUPPORT_NOTES = {
    tawami.fixed_free_distributed: DISTRIBUTED_NOTE,
    tawami.supported_supported_distributed: DISTRIBUTED_NOTE,
    tawami.fixed_fixed_distributed: DISTRIBUTED_NOTE,
}


def symbol_text(variable_name):
    """プログラムの変数名を、数式の記号に直す（例：sigma_B は、σ の右下に小さい B が付いた記号になる）"""
    return variable_name.replace("_in", "_{in}").replace("_narrow", "_{narrow}").replace("delta", r"\delta").replace("sigma", r"\sigma")


def paint_unknown(text, variable_name, unknown_names):
    """「求める」を付けた変数なら、数式の中の記号や数値を、青くする（画面の答えの欄と同じ青。\textcolor：文字の色を変える、TeX の命令）"""
    if variable_name in unknown_names:
        return rf"\textcolor{{#1f5fa8}}{{{text}}}"                                     # f 文字列の中の {{ と }} は、ふつうの { と } になる
    return text


def formula_text(variable_name, right_side, table, unknown_names):
    """数式を「記号の式 ＝ 数値を入れた式 ＝ 答え」の形にして返す（計算できなかったときは、table に None を渡すと、記号の式だけになる。unknown_names：「求める」を付けた変数名のリスト）"""
    with_symbols = right_side.replace(" * ", " ")                                      # 記号の式：掛け算の印を省く
    for other_name in VARIABLE_INFO:
        with_symbols = with_symbols.replace(f"<{other_name}>", paint_unknown(symbol_text(other_name), other_name, unknown_names))
    formula = f"{paint_unknown(symbol_text(variable_name), variable_name, unknown_names)} = {with_symbols}"
    if table is None:
        return f"${formula}$"                                                          # $ で囲んだ所が、数式として表示される

    with_numbers = right_side.replace("*", r"\times")                                  # 数値の式：計算した表の値を入れる
    for other_name in table.index:
        with_numbers = with_numbers.replace(f"<{other_name}>", paint_unknown(number_text(table.loc[other_name, "値"]), other_name, unknown_names))
    answer = paint_unknown(number_text(table.loc[variable_name, "値"]), variable_name, unknown_names)
    if with_numbers != answer:                                                         # 「= 10.76 = 10.76」のように、同じ数が並ぶときは省く
        formula = f"{formula} = {with_numbers}"
    return f"${formula} = {answer}$ {unit_text(variable_name)}"


def break_at_equals(formula):
    """長い数式が「＝」の前で折り返すように、2つ目からの「＝」の前で、数式を区切る（例：$I = A = 2$ [mm⁴] → $I = A$ $= 2$ [mm⁴]）"""
    symbol, *parts = formula.split(" = ")                                              # 「＝」で分ける（*parts：残り全部を、リストで受け取る）
    if len(parts) == 1:                                                                # 記号の式だけのときは、区切る所が無い
        return formula
    middle_parts = "".join(f" $= {part}$" for part in parts[1:-1])                     # 真ん中の式（[1:-1]：最初と最後を除く）
    return f'{symbol} = {parts[0]}${middle_parts} <span class="nowrap">$= {parts[-1]}</span>'    # 答えと単位は、途中で折り返さない


def target_text(variable_name, table, target):
    """安全率を目標と比べる数式を返す（例：S = 2.07 は目標 2 以上なので「≧ 2 ○」）"""
    if table.loc[variable_name, "値"] >= target:
        return rf"$\geqq {target:g}$ ○"
    return rf"$\lt {target:g}$ ×"


def explain_equations(equation_names, unknown_names):
    """式が何本で、分からない値が何個かを、文にして返す（equation_names：画面に出す数式の、求める変数のリスト）"""
    middle_names = [variable_name for variable_name in equation_names if variable_name not in [*ADJUSTED_ORDER, "S", "S_f"]]    # 計算の途中で出てくる値（例：I、Z、M）
    unknown_symbols = "、".join(f"${paint_unknown(symbol_text(variable_name), variable_name, unknown_names)}$" for variable_name in unknown_names)
    middle_symbols = "、".join(f"${symbol_text(variable_name)}$" for variable_name in middle_names)
    equation_count, unknown_count = len(equation_names), len(unknown_names) + len(middle_names)
    explanation = f"次の{equation_count}本の式を、全部同時に満たす値を求めています（連立方程式）。分からない値は、「求める」を付けた{len(unknown_names)}個（青い記号の {unknown_symbols}）と、途中の値の{len(middle_names)}個（{middle_symbols}）です。"
    if unknown_count == equation_count:
        return f"{explanation}式と同じ数なので、答えが決まります。"
    if unknown_count == equation_count + 1:
        return f"{explanation}式より1個多いので、「2つの安全率のうち、厳しい方を、ちょうど目標にする」という条件も使っています。"
    return f"{explanation}式と同じ数ではないので、答えが決まりません。"


def powers_to_symbols(variable_powers):
    """[["sigma_B", 1], ["l", 2]] を、数式の記号の並び（σ_B l²）にする"""
    return " ".join(symbol_text(variable_name) if power == 1 else f"{symbol_text(variable_name)}^{power}" for variable_name, power in variable_powers)    # join：間に空白をはさんで、1つの文字につなぐ


def proportion_text(proportion):
    """安全率が何に比例するかの数式を返す（proportion：advice.find_proportion が返した、分数の上と下。上は緑、下は赤にする。\\propto：比例を表す記号 ∝）"""
    above, below = proportion
    return rf"$S, S_f \propto \dfrac{{\textcolor{{#1b6b30}}{{{powers_to_symbols(above)}}}}}{{\textcolor{{#b3261e}}{{{powers_to_symbols(below)}}}}}$"    # f 文字列の中の {{ と }} は、ふつうの { と } になる


def explain_proportion(proportion):
    """比例の式の読み方を、文にして返す"""
    above, below = proportion
    explanation = '1 から 4 の式をまとめると、2つの安全率は、この分数に比例します。<span class="stronger">上の値</span>は、増やすと強くなり、<span class="weaker">下の値</span>は、増やすと弱くなります。'
    if ["Z", 1] in above:                                                              # 断面の寸法の代わりに、途中の値で書いたとき
        explanation += "<br>$Z$ は断面係数で、断面が厚いほど大きくなります。"
    if ["e", 1] in below:
        explanation += "<br>$e$ は、中立軸から遠い方の端までの距離で、断面が薄いほど小さくなります。"
    return explanation
