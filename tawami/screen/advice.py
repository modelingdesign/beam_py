"""答えの求め方、判定、直し方（操作画面で使う）

計算は calculate_beam に任せ、ここには計算式を書かない。画面への表示もしない。
どの関数にも、画面で選んだ内容を、次の形の辞書（design）にまとめて渡す。
  design = {
      "section": rectangle, "size_names": ["w", "h"],       断面の関数（かっこは付けない）と、断面の寸法の変数名
      "support": fixed_free, "fatigue": fatigue_one_way,    支え方と、疲労の関数
      "w": 5, "h": 0.7,                                     断面の寸法 [mm]
      "E": 2300, "l": 15, "delta": 2, "F": unknown1,        弾性率 [MPa]、梁の長さ [mm]、たわみ [mm]、押す力 [N]
      "sigma_B": 45, "a": 1.9, "b": 0.15, "N": 1e6,         引張強さ [MPa]、S-N曲線の係数、繰り返し回数 [回]
  }
知りたい値には、数値の代わりに unknown1 を書く。知りたい値が2つあるときは、もう1つに unknown2 を書く。
"""
import math                                                  # 切り上げ、切り捨てと、桁数の計算に使う
from tawami.variables import unknown1, unknown2, unknown3    # 知りたい値に書く変数
from tawami.sections import inverted_u_shape, i_shape, h_shape, c_shape    # 板が2枚ずつある断面の関数
from tawami.supports import fixed_fixed, fixed_fixed_distributed           # 両端固定梁の関数
from tawami.strength import bending_stress                   # 応力（一発破壊）
from tawami.solver import calculate_beam                     # 計算だけをする関数
from tawami.plots import count_text                          # 回数を、読みやすい文字にする関数

# 「求める」を選べる変数。安全率のほかに2つ以上選んだときは、この並びで一番前にある変数（例：F）が、ほかの値に合わせて、最後に決まる
# 弾性率や引張強さは、材料で決まっていて変えにくいので、入れない
# 横の板の厚み t_f は、T字形などで答えが見つからないことがあるので、入れない（厚みを変えても、曲がりにくさがほとんど変わらない所があるため）
UNKNOWN_ORDER = ["F", "delta", "w_in", "w_narrow", "w", "t_w", "h_in", "h", "d_in", "d", "l", "N", "S", "S_f"]
FACTOR_NAMES = ["S", "S_f"]                                  # 2つの安全率（一発破壊と、疲労破壊）


def calculate_design(design, S, S_f):
    """design の内容で計算して、結果の表を返す（S と S_f には、安全率の数値か、unknown2、unknown3 を書く）"""
    sizes = {size_name: design[size_name] for size_name in design["size_names"]}    # 断面の寸法だけを取り出す（例：{"w": 5, "h": 0.7}）
    try:
        table, answer_names = calculate_beam(
            design["section"](**sizes),                      # 例：rectangle(w=5, h=0.7)（**：辞書の中身を、w=5, h=0.7 の形に直して渡す）
            design["support"](E=design["E"], l=design["l"], delta=design["delta"], F=design["F"]),
            bending_stress(sigma_B=design["sigma_B"], S=S),
            design["fatigue"](a=design["a"], b=design["b"], N=design["N"], S_f=S_f),
        )
    except OverflowError:                                    # h**3 などが、計算できる桁数を超えたとき（from None：元の英語のエラーは出さない）
        raise ValueError("数字が大きすぎるか、小さすぎて、計算できません。けたを見直してください。") from None
    return table


def solve_for_targets(design, target_S, target_S_f):
    """知りたい値が2つある design を、2つの安全率が両方とも目標以上になるように解いて、結果の表を返す（厳しい方の安全率が、ちょうど目標の値になる）"""
    table = calculate_design(design, S=unknown3, S_f=target_S_f)                    # 疲労破壊の目標を、ちょうど満たす値を求める
    if table.loc["S", "値"] < target_S and design["N"] != unknown2:                 # それでは、一発破壊の目標に届かないなら（回数を変えても、S は変わらない）
        table = calculate_design(design, S=target_S, S_f=unknown3)                  # 一発破壊の目標を、ちょうど満たす値を求める
    return table


def check_sizes(section, values):
    """穴や板の厚みが大きすぎて、断面の形にならなければ、直し方の文を出して止める（section：断面の関数、values：{変数名: 数値} の辞書か、結果の表の「値」の列）"""
    flat_count = 2 if section in [i_shape, c_shape] else 1                          # 横の板の枚数
    wall_count = 2 if section in [inverted_u_shape, h_shape] else 1                 # 縦の板の枚数
    for inside_name, count, outside_name, inside_text, outside_text in [
        ["w_in",     1,          "w", "穴の幅", "断面の幅"],
        ["h_in",     1,          "h", "穴の高さ", "断面の高さ"],
        ["d_in",     1,          "d", "穴の直径", "断面の直径"],
        ["w_narrow", 1,          "w", "狭い方の幅", "断面の幅"],
        ["t_f",      flat_count, "h", f"横の板（{flat_count}枚）の厚みの合計", "断面の高さ"],
        ["t_w",      wall_count, "w", f"縦の板（{wall_count}枚）の厚みの合計", "断面の幅"],
    ]:
        if inside_name in values and outside_name in values and count*values[inside_name] >= values[outside_name]:
            raise ValueError(f"{inside_text} {count*values[inside_name]:.4g} [mm] を、{outside_text} {values[outside_name]:.4g} [mm] より小さくしてください。")


def without_factors(unknown_names):
    """知りたい値の変数名のリストから、安全率を除いて返す（例：["F", "h", "S", "S_f"] → ["F", "h"]）"""
    return [variable_name for variable_name in unknown_names if variable_name not in FACTOR_NAMES]


def solve_design(design, unknown_names, target_S, target_S_f):
    """知りたい値を求めて、[知りたい値が1つだけ残った design, 結果の表] を返す

    unknown_names：知りたい値の変数名を、UNKNOWN_ORDER の順に並べたリスト（3つか4つ）。数字で決めた安全率は、入れずに、design["S"] か design["S_f"] に書いておく
    3つのとき：そのまま連立方程式を解く
    4つのとき：安全率のほかに2つ求めるには、式が1本足りない。そこで、2つの安全率が、両方とも目標以上になるように求める
    """
    unknowns = dict(zip(unknown_names, [unknown1, unknown2, unknown3]))             # {"F": unknown1, …}（zip：2つのリストから、1つずつ取り出して組にする）
    unknown_design = {**design, **unknowns}                                         # design を写して、知りたい値だけを unknown1 などに替える
    if len(unknown_names) == 3:
        table = calculate_design(unknown_design, S=unknown_design["S"], S_f=unknown_design["S_f"])
    else:
        table = solve_for_targets(unknown_design, target_S, target_S_f)
    check_sizes(design["section"], table["値"])
    other_names = without_factors(unknown_names)
    solved_values = {variable_name: table.loc[variable_name, "値"] for variable_name in other_names}    # 求めた値
    return {**design, **solved_values, other_names[0]: unknown1}, table             # 一番前の1つだけを、知りたい値のまま残す（直し方やグラフで、値を変えながら計算し直すため）


def judge(design, table, target_S, target_S_f):
    """計算した表の安全率を、目標と比べて、判定を [色, 見出し, 説明] で返す（色は、marimo で使う言葉。danger：赤、warn：黄、success：緑）"""
    S, S_f = table.loc["S", "値"], table.loc["S_f", "値"]
    count = count_text(float(f"{table.loc['N', '値']:.4g}"))    # 繰り返し回数（例：100万回）。求めた回数は端数が付くので、4桁に丸める
    if S < 1:
        return ["danger", "× 壊れます", "1回力をかけただけで、壊れる計算です。"]
    if S_f < 1:
        solved_design = {**design, **dict(table["値"]), "F": unknown1, "N": unknown3}        # 求めた値を数値で書き込んで、力 F と、回数 N だけを、知りたい値にする
        breaking_table = calculate_design(solved_design, S=unknown2, S_f=1)                 # S_f=1 と書いて、ちょうど壊れる回数 N を求める
        breaking_count = breaking_table.loc["N", "値"]
        if breaking_count < 1000:                            # S-N曲線は、1000回より少ない所では当てにならないので、回数を出さない
            breaking_text = "1000回もくり返さないうちに"
        else:                                                # 回数は大まかな目安なので、上から2桁だけを出す（例：165700回 → 17万回）
            breaking_text = f"約{count_text(float(f'{breaking_count:.2g}'))}くり返すと"
        return ["danger", "× 壊れます", f"{breaking_text}、疲労で壊れる計算です。{count}まで、もちません。"]
    if S < target_S:                                         # S の目標は、元に戻る限界の目安を兼ねている（解説の4.5節）
        return ["warn", "△ 曲がったまま、戻らないおそれがあります", f"{count}くり返しても壊れない計算ですが、応力が大きいので、力を抜いても、元の形に戻らないおそれがあります。"]
    if S_f < target_S_f:
        return ["warn", "△ 余裕が足りません", f"{count}くり返しても壊れない計算ですが、材料のばらつきや、計算と実物の差を考えると、余裕が足りません。"]
    return ["success", "○ 壊れません", f"{count}くり返しても、壊れない計算です。たわみが大きすぎないかと、くり返した後に元の形へ戻るかは、別に確かめてください。"]


def find_cautions(design, table):
    """計算と実物の差が大きくなる条件に当てはまれば、その説明を、リストで返す（当てはまらなければ、空のリスト。範囲の決め方は、解説の3.4節と5.2節）"""
    values = table["値"]
    height = values["h"] if "h" in values else values["d"]   # 断面の高さ（円形では、直径）
    cautions = []
    if design["support"] in [fixed_fixed, fixed_fixed_distributed]:          # 両端固定梁は、たわむと引き伸ばされるので、ほかの梁より早くずれ始める
        if values["delta"] > height/2:
            cautions.append(f"たわみが、断面の高さの半分（{height/2:.3g} [mm]）より大きい")
    elif values["delta"] > values["l"]/10:
        cautions.append(f"たわみが、長さの1/10（{values['l']/10:.3g} [mm]）より大きい")
    length_ratio = 20 if "t_f" in values else 10             # 板を組み合わせた断面では、もっと長くないとずれる
    if values["l"] < length_ratio*height:
        cautions.append(f"長さが、断面の高さの{length_ratio}倍（{length_ratio*height:.3g} [mm]）より短い")
    if not 1e4 <= values["N"] <= 1e6:
        cautions.append("繰り返し回数が、1万回から100万回の範囲の外にある")
    return cautions


def safer_direction(design, table, variable_name):
    """値を少し大きくして計算し直し、安全率が上がるなら「以上」、下がるなら「以下」を返す（変わらないなら、空の文字を返す。table：今の値で計算した表）"""
    larger_design = {**design, variable_name: 1.01*design[variable_name]}           # 1 [%] だけ大きくする
    larger_table = calculate_design(larger_design, S=unknown2, S_f=unknown3)
    change = larger_table.loc["S", "値"]/table.loc["S", "値"]                       # 安全率が、何倍になったか
    if change > 1.001:
        return "以上"
    if change < 0.999:
        return "以下"
    return ""


def round_safely(number, direction):
    """有効数字3桁に丸める（目標を下回らないように、「以上」なら切り上げ、「以下」なら切り捨てる）"""
    digits = 2 - math.floor(math.log10(number))              # 小数点より下に残す桁数（例：20.42 なら 1、0.3777 なら 3）
    if direction == "以上":
        return round(math.ceil(number*10**digits)/10**digits, 10)    # ceil：切り上げ。round：0.30000000000000004 のような端数を消す
    return round(math.floor(number*10**digits)/10**digits, 10)       # floor：切り捨て


def factor_text(safety_factor):
    """安全率を、有効数字3桁の文字にする（1.996 が「2」と出て、目標に届いたように見えないように、切り捨てる）"""
    return f"{round_safely(safety_factor*(1 + 1e-9), '以下'):g}"      # 1 + 1e-9：ちょうど 2.07 のときに、計算の端数のせいで 2.06 にならないように、ほんの少しだけ大きくする


def find_limits(design, table, target_S, target_S_f):
    """値を1つだけ変えて、安全率の目標を2つとも満たすには、いくつにすればよいかを求める（design と table には、solve_design が返したものを渡す）

    [変数名, 限界の値, 向き, 限界の値で計算した表] のリストを返す（例：["l", 20.5, "以上", 表] は、梁の長さを 20.5 [mm] 以上にする、という意味）
    """
    limits = []
    for variable_name in ["l", "h", "d", "w", "t_w", "delta", "F"]:
        if variable_name not in design or design[variable_name] == unknown1:            # 選んだ断面に無い寸法と、ほかの値に合わせて決まる値は、飛ばす
            continue
        try:
            direction = safer_direction(design, table, variable_name)
            if direction == "":                                                         # 変えても安全率が変わらない値は、飛ばす
                continue
            limit_table = solve_for_targets({**design, variable_name: unknown2}, target_S, target_S_f)
            limit = limit_table.loc[variable_name, "値"]
            if math.isclose(limit, float(f"{design[variable_name]:.3g}")):              # 欄に入れた値が、ちょうど限界のとき（isclose：ほとんど同じか）
                limit = design[variable_name]                                           # そのまま使う（計算の端数のせいで、15 が 15.1 にならないように）
            else:
                limit = round_safely(limit, direction)
            rounded_table = calculate_design({**design, variable_name: limit}, S=unknown2, S_f=unknown3)    # 丸めた値で、計算し直す
            check_sizes(design["section"], rounded_table["値"])
        except ValueError:                                                              # どう変えても目標に届かないか、断面の形にならないなら、次の値へ進む
            continue
        limits.append([variable_name, limit, direction, rounded_table])
    return limits


def calculate_dimension_range(design, variable_name, limits):
    """値を1つだけ、少しずつ変えながら計算して、結果の表のリストを返す（寸法を変えたときの安全率のグラフに使う。limits には、find_limits の結果を渡す）"""
    values_to_include = [design[variable_name]]                              # 今の値
    for limit_name, limit, direction, limit_table in limits:                 # 目標を満たす限界の値も、グラフの範囲に入れる
        if limit_name == variable_name:
            values_to_include.append(limit)
    smallest, largest = 0.7*min(values_to_include), 1.3*max(values_to_include)
    tables = []
    for step in range(13):                                                   # 端から端までを12等分して、1つずつ計算する
        changed_design = {**design, variable_name: smallest + (largest - smallest)*step/12}
        try:
            table = calculate_design(changed_design, S=unknown2, S_f=unknown3)
            check_sizes(design["section"], table["値"])
        except ValueError:                                                   # 答えが無い寸法や、断面の形にならない寸法は、飛ばす
            continue
        tables.append(table)
    return tables
