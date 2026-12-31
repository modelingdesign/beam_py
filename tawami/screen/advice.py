"""判定と直し方（壊れるかどうかを決め、寸法をいくつにすればよいかを求める。操作画面で使う）

計算は calculate_beam に任せ、ここには計算式を書かない。画面への表示もしない。
どの関数にも、画面で選んだ内容を、次の形の辞書（design）にまとめて渡す。
  design = {
      "section": rectangle, "sizes": {"w": 5, "h": 0.7},    断面の関数（かっこは付けない）と、断面の寸法 [mm]
      "support": fixed_free, "l": 15,                       支え方の関数と、梁の長さ [mm]
      "delta": 2, "F": unknown1,                            たわみ量 [mm] と、押す力 [N]（先に決まっている方に数値を、もう一方に unknown1 を書く）
      "E": 2300, "sigma_B": 45,                             弾性率 [MPa] と、引張強さ [MPa]
      "fatigue": fatigue_one_way, "a": 1.9, "b": 0.15,      疲労の関数と、S-N曲線の係数
      "N": 1e6,                                             繰り返し回数 [回]
  }
"""
import math                                                  # 切り上げ、切り捨てと、桁数の計算に使う
from tawami.variables import unknown1, unknown2, unknown3    # 知りたい値に書く変数
from tawami.strength import bending_stress                   # 応力（一発破壊）
from tawami.solver import calculate_beam                     # 計算だけをする関数
from tawami.plots import count_text                          # 回数を、読みやすい文字にする関数


def calculate_design(design, S, S_f):
    """design の内容で計算して、結果の表を返す（S と S_f には、安全率の数値か、unknown2、unknown3 を書く）"""
    table, answer_names = calculate_beam(
        design["section"](**design["sizes"]),                # 例：rectangle(w=5, h=0.7)（**：辞書の中身を、w=5, h=0.7 の形に直して渡す）
        design["support"](E=design["E"], l=design["l"], delta=design["delta"], F=design["F"]),
        bending_stress(sigma_B=design["sigma_B"], S=S),
        design["fatigue"](a=design["a"], b=design["b"], N=design["N"], S_f=S_f),
    )
    return table


def change_value(design, variable_name, new_value):
    """値を1つだけ替えた、新しい design を返す（元の design は変えない）"""
    if variable_name in design["sizes"]:                     # 断面の寸法なら、sizes の中を替える
        new_sizes = {**design["sizes"], variable_name: new_value}    # {**辞書, 名前: 値}：辞書を写して、1つだけ替える
        return {**design, "sizes": new_sizes}
    return {**design, variable_name: new_value}


def size_problem(sizes):
    """穴が断面より大きいときに、直し方の文を返す（問題が無ければ、空の文字を返す）"""
    for hole_name, outside_name, meaning in [["w_in", "w", "幅"], ["h_in", "h", "高さ"], ["d_in", "d", "直径"]]:
        if hole_name in sizes and sizes[hole_name] >= sizes[outside_name]:
            return f"穴の{meaning}を、断面の{meaning}より小さくしてください。"
    return ""


def judge(design, table, target_S, target_S_f):
    """計算した表の安全率を、目標と比べて、判定を [色, 見出し, 説明] で返す（色は、marimo で使う言葉。danger：赤、warn：黄、success：緑）"""
    S, S_f = table.loc["S", "値"], table.loc["S_f", "値"]
    count = count_text(design["N"])                          # 繰り返し回数（例：100万回）
    if S < 1:
        return ["danger", "× 壊れます", "1回押しただけで、壊れる計算です。"]
    if S_f < 1:
        breaking_table = calculate_design({**design, "N": unknown3}, S=unknown2, S_f=1)    # S_f=1 と書いて、ちょうど壊れる回数 N を求める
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
    return ["success", "○ 壊れません", f"{count}くり返しても、壊れない計算です。くり返すうちに、少しずつ曲がっていくことがあるので、試作品で確かめてください。"]


def safer_directions(design):
    """安全率を上げるには、どの値を、どちらへ変えればよいかを、[変数名, 向き] のリストで返す（理由は、解説の4.3節の表）"""
    thickness = "d" if "d" in design["sizes"] else "h"       # たわむ向きの寸法（円形なら直径、長方形なら高さ）
    if design["F"] == unknown1:                              # 押す力が unknown1 なら、たわみ量が決まっている。長く、薄くするほど、壊れにくい
        return [["l", "以上"], [thickness, "以下"], ["delta", "以下"]]
    directions = [["l", "以下"], [thickness, "以上"], ["F", "以下"]]    # 押す力が決まっているなら、短く、厚くするほど、壊れにくい
    if "w" in design["sizes"]:                               # 長方形なら、幅を広げてもよい
        directions.append(["w", "以上"])
    return directions


def round_safely(number, direction):
    """有効数字3桁に丸める（目標を下回らないように、「以上」なら切り上げ、「以下」なら切り捨てる）"""
    digits = 2 - math.floor(math.log10(number))              # 小数点より下に残す桁数（例：20.42 なら 1、0.3777 なら 3）
    if direction == "以上":
        return round(math.ceil(number*10**digits)/10**digits, 10)    # ceil：切り上げ。round：0.30000000000000004 のような端数を消す
    return round(math.floor(number*10**digits)/10**digits, 10)       # floor：切り捨て


def find_limits(design, target_S, target_S_f):
    """値を1つだけ変えて、安全率の目標を2つとも満たすには、いくつにすればよいかを求める

    [変数名, 限界の値, 向き, 限界の値で計算した表] のリストを返す（例：["l", 20.5, "以上", 表] は、梁の長さを 20.5 [mm] 以上にする、という意味）
    """
    limits = []
    for variable_name, direction in safer_directions(design):
        try:
            unknown_design = change_value(design, variable_name, unknown2)              # 変える値を、知りたい値にする
            table = calculate_design(unknown_design, S=unknown3, S_f=target_S_f)        # 疲労破壊の目標を、ちょうど満たす値を求める
            if table.loc["S", "値"] < target_S:                                         # それでは、一発破壊の目標に届かないなら、
                table = calculate_design(unknown_design, S=target_S, S_f=unknown3)      # 一発破壊の目標を、ちょうど満たす値を求める
        except ValueError:                                                              # どう変えても目標に届かないなら、次の値へ進む
            continue
        limit = round_safely(table.loc[variable_name, "値"], direction)
        limit_design = change_value(design, variable_name, limit)
        if size_problem(limit_design["sizes"]) == "":                                   # 穴より小さい断面になる答えは、使わない
            limits.append([variable_name, limit, direction, calculate_design(limit_design, S=unknown2, S_f=unknown3)])
    return limits


def calculate_dimension_range(design, variable_name, limits):
    """値を1つだけ、少しずつ変えながら計算して、結果の表のリストを返す（寸法を変えたときの安全率のグラフに使う。limits には、find_limits の結果を渡す）"""
    values_to_include = [{**design, **design["sizes"]}[variable_name]]       # 今の値（2つの辞書を1つにまとめてから、取り出す）
    for limit_name, limit, direction, limit_table in limits:                 # 目標を満たす限界の値も、グラフの範囲に入れる
        if limit_name == variable_name:
            values_to_include.append(limit)
    smallest, largest = 0.7*min(values_to_include), 1.3*max(values_to_include)
    tables = []
    for step in range(13):                                                   # 端から端までを12等分して、1つずつ計算する
        changed_design = change_value(design, variable_name, smallest + (largest - smallest)*step/12)
        if size_problem(changed_design["sizes"]) == "":                      # 穴より小さい断面は、計算しない
            tables.append(calculate_design(changed_design, S=unknown2, S_f=unknown3))
    return tables
