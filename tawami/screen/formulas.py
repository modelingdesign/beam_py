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

# 1. 断面の形：{断面の関数: [[求める変数, 式の右辺], …]}（計算する順に並べる）
SECTION_FORMULAS = {
    tawami.rectangle: [["I", r"\dfrac{<w> * <h>^3}{12}"], ["Z", r"\dfrac{<w> * <h>^2}{6}"]],
    tawami.hollow_rectangle: [["I", r"\dfrac{<w> * <h>^3 - <w_in> * <h_in>^3}{12}"], ["Z", r"\dfrac{<I>}{<h>/2}"]],
    tawami.circle: [["I", r"\dfrac{\pi * <d>^4}{64}"], ["Z", r"\dfrac{\pi * <d>^3}{32}"]],
    tawami.hollow_circle: [["I", r"\dfrac{\pi * (<d>^4 - <d_in>^4)}{64}"], ["Z", r"\dfrac{<I>}{<d>/2}"]],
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

# 求める変数の、やさしい説明（1 から 4 は、画面のまとまりの番号）
EXPLANATIONS = {
    "I": "大きいほど、曲がりにくい",
    "Z": "大きいほど、応力が小さくなる",
    "F": "δ だけたわませるのに必要な力（I は 1 の値）",
    "delta": "F の力をかけたときに、たわむ量（I は 1 の値）",
    "M": "梁を曲げようとする力の大きさ",
    "sigma": "断面の上と下の端に働く力の強さ（M は 2、Z は 1 の値）",
    "S": "引張強さが、応力の何倍か。1 未満なら、1回で壊れる",
    "sigma_w": "反対側にも力をかけるとき、N 回で壊れる応力",
    "sigma_N": "上の値を、選んだ力のかけ方に合わせて直したもの",
    "S_f": "N 回で壊れる応力が、曲げ応力の何倍か。1 未満なら、N 回までに壊れる",
}

# 直し方の理由：1 から 3 の式をまとめた、曲げ応力の式（{求める変数: 説明}）
REASONS = {
    "F": r"""たわみが決まっているとき、1 から 3 の式をまとめると、曲げ応力は $\sigma = \dfrac{C E e \delta}{l^2}$ になります（$C$：支え方で決まる数、$e$：断面の高さの半分）。
        長さの2乗で割るので、**長くする**のが、一番応力を下げやすい方法です。厚くすると、逆に応力が大きくなります。幅は、変えても応力は変わらず、力だけが変わります。""",
    "delta": r"""力が決まっているとき、1 から 3 の式をまとめると、曲げ応力は $\sigma = \dfrac{F l}{C Z}$ になります（$C$：支え方で決まる数）。
        断面係数 $Z$ は、厚くすると大きく増えるので、**厚くする**のが、一番応力を下げやすい方法です。短くしても、応力は下がります。""",
}


def symbol_text(variable_name):
    """プログラムの変数名を、数式の記号に直す（例：sigma_B は、σ の右下に小さい B が付いた記号になる）"""
    return variable_name.replace("_in", "_{in}").replace("delta", r"\delta").replace("sigma", r"\sigma")


def unit_text(variable_name):
    """単位を、画面で読みやすい文字に直す（例：[mm^4] → [mm⁴]。単位の無い安全率などは、何も書かない）"""
    unit = VARIABLE_INFO[variable_name][0]
    return unit.replace("^3", "³").replace("^4", "⁴").replace("*", "·").replace("[-]", "")


def number_text(number, digits):
    """有効数字 digits 桁の文字にする（1830000 が 1.83e+06 とならないように、桁を省かずに書く）"""
    rounded_number = float(f"{number:.{digits}g}")
    return f"{rounded_number:.10g}"


def formula_text(variable_name, right_side, table):
    """数式を「記号の式 ＝ 数値を入れた式 ＝ 答え」の形にして返す（計算できなかったときは、table に None を渡すと、記号の式だけになる）"""
    with_symbols = right_side.replace(" * ", " ")                                      # 記号の式：掛け算の印を省く
    for other_name in VARIABLE_INFO:
        with_symbols = with_symbols.replace(f"<{other_name}>", symbol_text(other_name))
    formula = f"{symbol_text(variable_name)} = {with_symbols}"
    if table is None:
        return f"${formula}$"                                                          # $ で囲んだ所が、数式として表示される

    with_numbers = right_side.replace("*", r"\times")                                  # 数値の式：計算した表の値を入れる
    for other_name in table.index:
        with_numbers = with_numbers.replace(f"<{other_name}>", number_text(table.loc[other_name, "値"], digits=4))
    answer = number_text(table.loc[variable_name, "値"], digits=4)
    if with_numbers != answer:                                                         # 「= 10.76 = 10.76」のように、同じ数が並ぶときは省く
        formula = f"{formula} = {with_numbers}"
    return f"${formula} = {answer}$ {unit_text(variable_name)}"


def target_text(variable_name, table, target):
    """安全率を目標と比べる数式を返す（例：S = 2.07 は目標 2 以上なので「≧ 2 ○」）"""
    if table.loc[variable_name, "値"] >= target:
        return rf"$\geqq {target:g}$ ○"
    return rf"$\lt {target:g}$ ×"
