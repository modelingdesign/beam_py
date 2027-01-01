"""操作画面に出す数式が、計算に使う式と合っているかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import math                                                 # 円周率と、数値の比較に使う
import tawami                                               # 断面、支え方、疲労の関数
from tawami import unknown1, unknown2, unknown3             # 知りたい値に書く変数
from tawami.screen import formulas                          # 調べる数式

# 断面の関数と、計算に使う寸法
SECTION_SIZES = {
    tawami.rectangle: {"w": 5, "h": 0.7},
    tawami.hollow_rectangle: {"w": 5, "h": 2, "w_in": 3, "h_in": 1},
    tawami.circle: {"d": 1.5},
    tawami.hollow_circle: {"d": 2, "d_in": 1},
    tawami.ellipse: {"w": 5, "h": 2},
    tawami.triangle: {"w": 5, "h": 2},
    tawami.trapezoid: {"w": 5, "w_narrow": 3, "h": 2},
    tawami.t_shape: {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.7},
    tawami.inverted_u_shape: {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.7},
    tawami.inverted_l_shape: {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.7},
    tawami.i_shape: {"w": 6, "h": 3, "t_f": 0.8, "t_w": 0.7},
    tawami.h_shape: {"w": 6, "h": 3, "t_f": 0.8, "t_w": 0.7},
    tawami.c_shape: {"w": 6, "h": 3, "t_f": 0.8, "t_w": 0.7},
}


def calculate(section, support, fatigue):
    """解説の1.4節の材料と長さで計算して、結果の表を返す"""
    table, answer_names = tawami.calculate_beam(
        section(**SECTION_SIZES[section]),                  # 「**」：辞書の中身を、w=5, h=0.7 の形に直して渡す
        support(E=2300, l=15, delta=2, F=unknown1),
        tawami.bending_stress(sigma_B=45, S=unknown2),
        fatigue(a=1.9, b=0.15, N=1e6, S_f=unknown3),
    )
    return table


def calculate_right_side(right_side, table):
    """画面に出す数式（TeX）の右辺を、Python の式に直して計算する（例：\\dfrac{<M>}{<Z>} → ((8.766)/(0.4083))）"""
    python_text = right_side.replace("^{<b>}", "^<b>").replace("^", "**").replace(r"\pi", "math.pi")
    python_text = python_text.replace(r"\dfrac{", "((").replace("}{", ")/(").replace("}", "))")
    for variable_name in table.index:
        python_text = python_text.replace(f"<{variable_name}>", f"{table.loc[variable_name, '値']}")
    return eval(python_text)                                # eval：文字で書いた Python の式を計算する


def test_all_formulas():
    """断面、支え方、使い方を変えても、画面の数式で計算した値が、プログラムで計算した値と同じか"""
    for section in SECTION_SIZES:
        for support in formulas.SUPPORT_FORMULAS:
            for fatigue in [tawami.fatigue_one_way, tawami.fatigue_two_way]:
                table = calculate(section, support, fatigue)
                formula_list = formulas.SECTION_FORMULAS[section] + formulas.STRENGTH_FORMULAS + formulas.FATIGUE_FORMULAS[fatigue]
                formula_list = formula_list + list(formulas.SUPPORT_FORMULAS[support].items())    # items()：{変数: 右辺} を、[変数, 右辺] の組に直す
                section_names = [name for name in section(**SECTION_SIZES[section])[2] if name not in SECTION_SIZES[section]]    # 断面の関数が計算する変数（寸法のほか）
                assert [name for name, right_side in formulas.SECTION_FORMULAS[section]] == section_names                       # 全部の数式が、画面にあるか
                assert len(formula_list) == 8 + len(section_names)    # 支え方3つ（F、delta、M）、一発破壊2つ、疲労破壊3つと、断面
                for variable_name, right_side in formula_list:
                    assert variable_name in formulas.EXPLANATIONS
                    assert math.isclose(calculate_right_side(right_side, table), table.loc[variable_name, "値"], rel_tol=1e-6), f"{section} {support} {variable_name}"


def test_reasons():
    """直し方の理由に出す、曲げ応力をまとめた式（σ = C E e δ / l^2 と、σ = F l / (C Z)）が、計算した応力と合うか"""
    # [支え方の関数, たわみ量が決まっているときの C, 押す力が決まっているときの C] … 解説の3.1節の表の、C_sigma と C_M
    for support, sigma_constant, moment_constant in [
        [tawami.fixed_free, 3, 1], [tawami.supported_supported, 12, 4], [tawami.fixed_fixed, 24, 8],
        [tawami.fixed_free_distributed, 4, 2], [tawami.supported_supported_distributed, 9.6, 8], [tawami.fixed_fixed_distributed, 32, 12],
    ]:
        values = calculate(tawami.rectangle, support, tawami.fatigue_one_way)["値"]
        half_height = values["h"]/2
        assert math.isclose(sigma_constant*values["E"]*half_height*values["delta"]/values["l"]**2, values["sigma"], rel_tol=1e-6)
        assert math.isclose(values["F"]*values["l"]/(moment_constant*values["Z"]), values["sigma"], rel_tol=1e-6)


def test_formula_text():
    """「記号の式 ＝ 数値を入れた式 ＝ 答え」の形になるか。計算できなかったときは、記号の式だけになるか"""
    table = calculate(tawami.rectangle, tawami.fixed_free, tawami.fatigue_two_way)
    variable_name, right_side = formulas.SECTION_FORMULAS[tawami.rectangle][0]
    assert formulas.formula_text(variable_name, right_side, table) == r"$I = \dfrac{w h^3}{12} = \dfrac{5 \times 0.7^3}{12} = 0.1429$ [mm⁴]"
    assert formulas.formula_text(variable_name, right_side, None) == r"$I = \dfrac{w h^3}{12}$"
    assert formulas.formula_text("sigma_N", "<sigma_w>", table) == r"$\sigma_N = \sigma_w = 10.76$ [MPa]"    # 同じ数は、2回書かない


def test_break_at_equals():
    """2つ目からの「＝」の前で、数式が区切られるか。記号の式だけなら、そのままか"""
    assert formulas.break_at_equals("$I = A = B = 2$ [mm⁴]") == '$I = A$ $= B$ <span class="nowrap">$= 2$ [mm⁴]</span>'
    assert formulas.break_at_equals("$h_w = h - t_f = 2$ [mm]") == '$h_w = h - t_f$ <span class="nowrap">$= 2$ [mm]</span>'
    assert formulas.break_at_equals("$I = A$") == "$I = A$"


def test_target_text():
    """安全率が目標に届いているかどうかで、数式の不等号と印が変わるか（この例の S は約2.1）"""
    table = calculate(tawami.rectangle, tawami.fixed_free, tawami.fatigue_one_way)
    assert formulas.target_text("S", table, 2) == r"$\geqq 2$ ○"
    assert formulas.target_text("S", table, 3) == r"$\lt 3$ ×"


def test_number_text():
    """大きい数や小さい数が、1.83e+06 のような書き方にならないか"""
    assert formulas.number_text(1830000) == "1830000"
    assert formulas.number_text(0.09177) == "0.09177"
    assert formulas.number_text(2.0) == "2"
