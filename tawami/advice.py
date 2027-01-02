"""判定、注意、直し方、強くする向きを求める（solve_beam と、操作画面で使う。ここでは表示しない）

どの関数にも、example.py と同じように並べた関数のリスト（parts）か、calculate_beam が返した結果の表（table）を渡す。
targets は、安全率の目標を {"S": 2, "S_f": 1.5} の形で書いた辞書。
"""
import math                                                                    # 対数の計算と、数値の比較に使う
from tawami.variables import unknown1, unknown2, unknown3, unknown4            # 知りたい値に書く変数
from tawami.supports import fixed_fixed, fixed_fixed_distributed               # 両端固定梁の関数
from tawami.fatigue import breaking_count                                      # 壊れるまでの回数の計算
from tawami.solver import calculate_beam, change_values                        # 計算だけをする関数と、値を替えて作り直す関数
from tawami.solver import list_unknowns, count_unknowns, typed_values          # 知りたい値の名前、unknown の数、数値で決めた値を返す関数
from tawami.texts import count_text, round_safely                              # 回数を読みやすい文字にする関数と、安全な方へ丸める関数
from tawami.variables import VARIABLE_INFO                                     # 変数の単位と意味

# 値を1つ変えると、力とたわみの関係を保つために、もう1つの値も一緒に変わる。それを、知りたい値の中から選ぶ順番（一番前にあるものを選ぶ）
ADJUSTED_ORDER = ["F", "delta", "w_in", "w_narrow", "w", "t_w", "h_in", "h", "d_in", "d", "l", "N"]
# 大きくすると、強くなるか弱くなるかを調べる値
DESIGN_NAMES = ["l", "h", "d", "w", "h_in", "d_in", "w_in", "w_narrow", "t_f", "t_w", "delta", "F", "E"]
# 直し方（目標を満たす限界の値）を求める値
LIMIT_NAMES = ["l", "h", "d", "w", "t_w", "delta", "F"]


def find_adjusted_name(parts):
    """ほかの値を変えたときに、一緒に変わる値の変数名を返す（例：たわみが決まっていて、力を求めているときは "F"）"""
    unknown_names = list_unknowns(parts)
    for variable_name in [*ADJUSTED_ORDER, *unknown_names]:                    # 上の順番に無い値（弾性率など）だけを求めているときは、その値にする
        if variable_name in unknown_names:
            return variable_name


def meets_targets(table, targets):
    """計算した安全率が、どちらも目標以上か（疲労の関数を並べていないときは、一発破壊だけを比べる）"""
    return all(table.loc[factor_name, "値"] >= targets[factor_name] for factor_name in targets if factor_name in table.index)


def needs_targets(parts):
    """安全率の目標を使わないと解けないか（unknown が、いつもより1つ多く、どの安全率も、数値で決めていないとき）"""
    return count_unknowns(parts) == len(parts) and "S" in list_unknowns(parts) and "S_f" not in typed_values(parts)


def calculate_for_targets(parts, targets):
    """計算して、結果の表を返す。unknown がいつもより1つ多いときは、式が1本足りないので、厳しい方の安全率を、ちょうど目標の値にする"""
    if not needs_targets(parts):
        return calculate_beam(*parts)[0]
    unknown_names = list_unknowns(parts)
    factor_names = [factor_name for factor_name in ["S_f", "S"] if factor_name in unknown_names]    # 知りたい安全率（疲労の関数を並べていないときは、S だけ）
    for factor_name in factor_names:                                           # 疲労破壊、一発破壊の順に、1つを目標の値に決めて解いてみる
        table = calculate_beam(*change_values(parts, {factor_name: targets[factor_name]}))[0]
        if meets_targets(table, targets) or "N" in unknown_names:              # 両方とも目標以上なら、それが答え（回数を変えても S は変わらないので、回数を求めるときは、S_f だけを合わせる）
            break
    return table


def judge_beam(table, targets):
    """計算した安全率を、目標と比べて、判定を [見出し, 説明] で返す"""
    values = table["値"]
    repeat_text = "1回力をかけても"                                            # 疲労の関数を並べていないとき
    if values["S"] < 1:
        return ["× 壊れます", "1回力をかけただけで、壊れる計算です。"]
    if "S_f" in values:
        count = count_text(float(f"{values['N']:.4g}"))                        # 繰り返し回数（例：100万回）。求めた回数は端数が付くので、4桁に丸める
        repeat_text = f"{count}くり返しても"
        if math.isclose(values["S_f"], 1):                                     # S_f を 1 に決めて、壊れるまでの回数を求めたとき（isclose：ほとんど同じか）
            return ["△ 余裕が足りません", f"{count}くり返すと、ちょうど壊れる計算です。余裕は、まったくありません。"]
        if values["S_f"] < 1:
            last_count = breaking_count(values)                                # 壊れるまでの回数
            if last_count < 1000:                                              # S-N曲線は、1000回より少ない所では当てにならないので、回数を出さない
                breaking_text = "1000回もくり返さないうちに"
            else:                                                              # 回数は大まかな目安なので、上から2桁だけを出す（例：165700回 → 17万回）
                breaking_text = f"約{count_text(float(f'{last_count:.2g}'))}くり返すと"
            return ["× 壊れます", f"{breaking_text}、疲労で壊れる計算です。{count}まで、もちません。"]
    if values["S"] < targets["S"]:                                             # S の目標は、元に戻る限界の目安を兼ねている（解説の4.5節）
        return ["△ 曲がったまま、戻らないおそれがあります", f"{repeat_text}壊れない計算ですが、応力が大きいので、力を抜いても、元の形に戻らないおそれがあります。"]
    if not meets_targets(table, targets):
        return ["△ 余裕が足りません", f"{repeat_text}壊れない計算ですが、材料のばらつきや、計算と実物の差を考えると、余裕が足りません。"]
    if "S_f" not in values:
        return ["○ 壊れません", "1回力をかけても、壊れない計算です。くり返し力をかけるときは、疲労の関数も並べて確かめてください。"]
    return ["○ 壊れません", f"{repeat_text}、壊れない計算です。たわみが大きすぎないかと、くり返した後に元の形へ戻るかは、別に確かめてください。"]


def find_cautions(parts, table):
    """計算と実物の差が大きくなる条件に、当てはまるものを、文のリストで返す（くわしくは、解説の3.4節）"""
    values = table["値"]
    functions = [part[3] for part in parts]                                    # 並べた関数（part[3]：関数が返す4つのうちの、最後の1つ）
    height = values["h"] if "h" in values else values["d"]                     # 断面の高さ（円形では、直径）
    cautions = []
    if fixed_fixed in functions or fixed_fixed_distributed in functions:
        if values["delta"] > height/2:
            cautions.append(f"たわみが、断面の高さの半分（{height/2:.3g} [mm]）より大きい")
    elif values["delta"] > values["l"]/10:
        cautions.append(f"たわみが、長さの1/10（{values['l']/10:.3g} [mm]）より大きい")
    height_ratio = 20 if "t_f" in values else 10                               # 板を組み合わせた断面（横の板の厚み t_f がある断面）では、もっと長くないと、差が大きい
    if values["l"] < height_ratio*height:
        cautions.append(f"長さが、断面の高さの{height_ratio}倍（{height_ratio*height:.3g} [mm]）より短い")
    if "N" in values and not 1e4 <= values["N"] <= 1e6:
        cautions.append("繰り返し回数が、1万回から100万回の範囲の外にある")
    return cautions


def make_changeable_parts(parts, table):
    """値を1つだけ変えて計算し直せるように、求まった値を数値で書き込む。一緒に変わる値と、2つの安全率だけを、知りたい値のまま残す"""
    return change_values(parts, {**table["値"], find_adjusted_name(parts): unknown1, "S": unknown2, "S_f": unknown3})    # {**表の列, 名前: 値}：表の値を全部写して、3つだけを替える


def find_powers(parts, table):
    """値を1つだけ大きくして計算し直し、安全率が、その値の何乗に比例するかを、{変数名: 何乗か} の辞書で返す

    例：長さ l の2乗に比例するなら 2、たわみ delta に反比例するなら -1、関係が無ければ 0
    2つの安全率は、どちらも応力に反比例するので、応力の変わり方を見れば、両方の変わり方が分かる
    """
    changeable_parts, adjusted_name = make_changeable_parts(parts, table), find_adjusted_name(parts)
    powers = {}
    for variable_name in DESIGN_NAMES:
        if variable_name not in table.index or variable_name == adjusted_name:    # 並べた関数に無い値と、一緒に変わる値は、飛ばす
            continue
        try:
            larger_parts = change_values(changeable_parts, {variable_name: 1.01*table.loc[variable_name, "値"]})    # 1 [%] だけ大きくする
            stress_ratio = calculate_beam(*larger_parts)[0].loc["sigma", "値"]/table.loc["sigma", "値"]            # 応力が、何倍になったか
        except ValueError:                                                     # 大きくすると、断面の形にならない
            continue
        powers[variable_name] = -math.log(stress_ratio)/math.log(1.01)         # 応力が 1.01 倍の2乗で小さくなったなら、2 になる
    return powers


def find_proportion(parts, powers):
    """安全率が何に比例するかを、[[分数の上に来る [変数名, 何乗か], …], [下に来る [変数名, 何乗か], …]] の形で返す（簡単な式にならないときは、None を返す）

    例：たわみが決まっている長方形の梁は、S ∝ sigma_B*l^2 / (E*h*delta) なので、[[["sigma_B", 1], ["l", 2]], [["E", 1], ["h", 1], ["delta", 1]]]
    """
    adjusted_name = find_adjusted_name(parts)
    if adjusted_name not in ["F", "delta"]:                                    # 力とたわみの両方が決まっているときは、寸法も一緒に変わるので、簡単な式にならない
        return None
    size_powers = {variable_name: power for variable_name, power in powers.items() if variable_name not in ["l", "delta", "F", "E"]}    # 断面の寸法
    if any(abs(power - round(power)) > 0.01 for power in size_powers.values()):    # きれいな何乗にならない断面（T字形など）では、寸法の代わりに、途中の値で書く
        size_powers = {"e": -1} if adjusted_name == "F" else {"Z": 1}          # e：中立軸から遠い方の端までの距離、Z：断面係数
    all_powers = {"sigma_B": 1, "E": powers.get("E", 0), **dict(reversed(size_powers.items()))}    # 安全率は、引張強さ sigma_B に比例する。reversed：寸法の順番を逆にする（見慣れた w*h^2 の形になるように、幅を先に書く）
    for variable_name in ["delta", "F", "l"]:
        all_powers[variable_name] = powers.get(variable_name, 0)               # get：調べていない値（例：求めた力 F）は、0 乗とする
    above = [[variable_name, round(power)] for variable_name, power in all_powers.items() if round(power) > 0]
    below = [[variable_name, -round(power)] for variable_name, power in all_powers.items() if round(power) < 0]
    return [above, below]


def explain_direction(parts):
    """どういう梁ほど壊れにくいかを、1つの文で返す（たわみと力の、どちらが決まっているかで、逆になる）"""
    adjusted_name = find_adjusted_name(parts)
    if adjusted_name == "F":
        return "たわみが決まっているときは、ゆるやかに曲がる、長くて薄い梁ほど、壊れにくくなります。"
    if adjusted_name == "delta":
        return "力が決まっているときは、曲がりにくい、短くて厚い梁ほど、壊れにくくなります。"
    return f"力とたわみの両方が決まっているので、1つの値を変えると、{VARIABLE_INFO[adjusted_name][1]}も一緒に変わります。"


def find_limits(parts, table, powers, targets):
    """値を1つだけ変えて、安全率の目標を2つとも満たすには、いくつにすればよいかを求める（powers：find_powers が返した辞書）

    {変数名: [限界の値, 向き, 限界の値で計算した表]} の辞書を返す（例："l": [20.5, "以上", 表] は、梁の長さを 20.5 [mm] 以上にする、という意味）
    """
    changeable_parts = make_changeable_parts(parts, table)
    limits = {}
    for variable_name in LIMIT_NAMES:
        if abs(powers.get(variable_name, 0)) < 0.1:                            # 並べた関数に無い値と、変えても強さがほとんど変わらない値は、飛ばす
            continue
        direction = "以上" if powers[variable_name] > 0 else "以下"
        current_value = table.loc[variable_name, "値"]
        try:
            limit = calculate_for_targets(change_values(changeable_parts, {variable_name: unknown4}), targets).loc[variable_name, "値"]
            if math.isclose(limit, float(f"{current_value:.3g}")):             # 今の値が、ちょうど限界のとき
                limit = current_value                                          # そのまま使う（計算の端数のせいで、15 が 15.1 にならないように）
            else:
                limit = round_safely(limit, direction)
            limit_table = calculate_beam(*change_values(changeable_parts, {variable_name: limit}))[0]    # 丸めた値で、計算し直す
        except ValueError:                                                     # どう変えても目標に届かないか、断面の形にならないなら、次の値へ進む
            continue
        limits[variable_name] = [limit, direction, limit_table]
    return limits


def calculate_range(parts, table, variable_name, limits):
    """値を1つだけ、少しずつ変えながら計算して、結果の表のリストを返す（寸法を変えたときの安全率のグラフに使う。limits：find_limits が返した辞書）"""
    values_to_include = [table.loc[variable_name, "値"]]                       # 今の値
    if variable_name in limits:                                                # 目標を満たす限界の値も、グラフの範囲に入れる
        values_to_include.append(limits[variable_name][0])
    smallest, largest = 0.7*min(values_to_include), 1.3*max(values_to_include)
    changeable_parts = make_changeable_parts(parts, table)
    tables = []
    for step in range(13):                                                     # 端から端までを12等分して、1つずつ計算する
        changed_parts = change_values(changeable_parts, {variable_name: smallest + (largest - smallest)*step/12})
        try:
            tables.append(calculate_beam(*changed_parts)[0])
        except ValueError:                                                     # 答えが無い寸法や、断面の形にならない寸法は、飛ばす
            continue
    return tables
