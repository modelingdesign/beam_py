"""計算できないときに、理由と、どうすれば計算できるかを調べる（solve_beam と、操作画面で使う。ここでは表示しない）

値を少しずつ変えながら計算し直して、安全率や力が、どこからどこまで動くのかを見る。
parts と targets は、advice.py と同じ（並べた関数のリストと、安全率の目標の辞書）。
usual_values は、知りたい値の、だいたいの大きさを {"w": 3.4, "h": 0.9} の形で書いた辞書（操作画面では、欄に残っている数値）。分からない値は、書かなくてよい。
"""
from tawami.advice import ADJUSTED_ORDER                               # 一緒に変わる値を選ぶ順番
from tawami.advice import calculate_for_targets, needs_targets, meets_targets    # 目標に合わせた計算、目標を使わないと解けないか、目標以上か
from tawami.solver import calculate_beam, change_values                # 計算だけをする関数と、値を替えて作り直す関数
from tawami.solver import check_positive, check_sizes                  # 0 以下の値と、断面の形にならない寸法を見つける関数
from tawami.solver import list_unknowns, count_unknowns, typed_values  # 知りたい値の名前、unknown の数、数値で決めた値を返す関数
from tawami.texts import factor_text, value_text                       # 安全率や値を、読みやすい文字にする関数
from tawami.variables import VARIABLE_INFO, unknown1, unknown2, unknown3    # 変数の単位と意味、知りたい値に書く変数


def has_usable_values(parts, values):
    """計算に使える値か（0 以下の値や、断面の形にならない寸法が無いか。values：{変数名: 数値} の辞書）"""
    try:
        check_positive(values)
        check_sizes([part[3] for part in parts], values)               # part[3]：並べた関数（関数が返す4つのうちの、最後の1つ）
    except ValueError:
        return False
    return True


def try_values(parts, variable_name, adjusted_name, usual_values):
    """値を1つだけ、小さい方から大きい方まで変えて計算し、[変えた値, 結果の表] のリストを返す（adjusted_name：それに合わせて変わる変数名）"""
    usual_value = usual_values.get(variable_name, 1e6 if variable_name == "N" else 10)    # get：だいたいの大きさが分からないときは、100万回か、10 [mm] とする
    other_values = {**usual_values, **typed_values(parts)}             # 変えない値（数値で決めていない値は、だいたいの大きさにしておく）
    possible_values = []
    for step in range(-200, 201):                                      # 1/100 倍から 100 倍まで、少しずつ変える
        value = usual_value*10**(step/100)
        if has_usable_values(parts, {**other_values, variable_name: value}):    # 断面の形になる値だけを残す
            possible_values.append(value)
    if possible_values == []:                                          # どの値でも、断面の形にならない
        return []
    results = []
    for step in range(5):                                              # その中から、両端を含めて5つを、等しい間隔で選んで計算する
        value = possible_values[(len(possible_values) - 1)*step//4]
        changed_parts = change_values(parts, {**other_values, variable_name: value, adjusted_name: unknown1, "S": unknown2, "S_f": unknown3})
        try:
            results.append([value, calculate_beam(*changed_parts)[0]])
        except ValueError:                                             # この値では、答えが無い
            continue
    return results


def explain_force_mismatch(parts, unknown_name, usual_values):
    """力とたわみの両方が数値で決まっていて、計算が合わないときの理由を返す（合うときは、空の文字を返す。unknown_name：知りたい値の変数名）"""
    typed = typed_values(parts)
    force_text, deflection_text = value_text("F", typed["F"]), value_text("delta", typed["delta"])
    if unknown_name == "N":                                            # 回数を変えても、力とたわみの関係は変わらない
        force = calculate_beam(*change_values(parts, {"F": unknown1, "N": 1e6, "S": unknown2, "S_f": unknown3}))[0].loc["F", "値"]    # 今の寸法で、決めた量だけたわませるのに必要な力
        return f"力とたわみの、両方が数値で決まっています。今の寸法で {deflection_text} たわませるには、{value_text('F', force)} の力が要るので、決めた力の {force_text} と合いません。押す力か、押した所のたわみの、どちらかを求めてください。"
    forces = [table.loc["F", "値"] for value, table in try_values(parts, unknown_name, "F", usual_values)]    # 寸法を変えたときの、必要な力
    if forces == [] or min(forces) <= typed["F"] <= max(forces):       # 力は合わせられるので、原因は、力とたわみではない
        return ""
    if typed["F"] < min(forces):
        limit_text = f"{value_text('F', min(forces))} より小さくなりません"
    else:
        limit_text = f"{value_text('F', max(forces))} より大きくなりません"
    return f"{VARIABLE_INFO[unknown_name][1]}をどう変えても、{deflection_text} たわませるのに必要な力は、{limit_text}。決めた力の {force_text} と合いません。"


def range_text(numbers):
    """安全率の範囲を「0.5 から 1.2」の形の文字にする（ほとんど同じなら、1つだけ書く）"""
    if max(numbers) < 1.01*min(numbers):
        return factor_text(min(numbers))
    return f"{factor_text(min(numbers))} から {factor_text(max(numbers))}"


def explain_trouble(parts, targets, usual_values):
    """計算できない理由を、文にして返す（unknown の数が合わないときと、使えない値があるときは、計算のエラーの文に直し方が書いてあるので、空の文字を返す）"""
    unknown_names = list_unknowns(parts)
    other_names = [variable_name for variable_name in ADJUSTED_ORDER if variable_name in unknown_names]    # 安全率のほかの、知りたい値
    typed = typed_values(parts)
    if (count_unknowns(parts) != len(parts) - 1 and not needs_targets(parts)) or not has_usable_values(parts, typed):
        return ""
    if other_names == [] or not set(unknown_names) <= {*other_names, "S", "S_f"}:    # 弾性率のような、材料の値を求めているときは、調べない（<=：左の集まりが、右の集まりに全部入っている）
        return ""
    if count_unknowns(parts) != len(unknown_names):                    # 同じ unknown1 を、2か所に書いているときも、調べない
        return ""
    typed_factors = [factor_name for factor_name in ["S", "S_f"] if factor_name in typed]    # 数値で決めた安全率
    adjusted_name = other_names[0]                                     # ほかの値に合わせて、最後に決まる変数名
    changed_name = other_names[1] if len(typed_factors) == 2 else other_names[-1]    # 安全率に合わせて決める変数名（安全率を2つとも決めたときは、繰り返し回数が後ろに入るので、真ん中を見る）
    if adjusted_name not in ["F", "delta"]:                            # 力とたわみの、両方が数値で決まっているとき
        mismatch_text = explain_force_mismatch(parts, adjusted_name, usual_values)
        if mismatch_text != "" or len(other_names) == 1:
            return mismatch_text
    results = try_values(parts, changed_name, adjusted_name, usual_values)
    meaning = VARIABLE_INFO[changed_name][1]
    if results == []:
        return f"{meaning}をどう変えても、ほかの値に合いません。"
    if len(typed_factors) == 2 and "N" not in other_names:             # 安全率を2つとも決めて、回数も決まっているとき
        last_table = results[-1][1]
        matching_S_f = typed["S"]*last_table.loc["S_f", "値"]/last_table.loc["S", "値"]    # S を決めたときの S_f（寸法を変えても、2つの比は変わらない）
        return f"材料と繰り返し回数が決まっていると、S を決めれば、S_f も決まります。S が {typed['S']:g} のとき、S_f は {factor_text(matching_S_f)} なので、決めた {typed['S_f']:g} にはなりません。繰り返し回数か、どちらかの安全率を、求める値にしてください。"

    factor_names = [factor_name for factor_name in targets if factor_name in results[0][1].index]    # 計算した安全率（疲労の関数を並べていないときは、S だけ）
    range_texts = {factor_name: range_text([table.loc[factor_name, "値"] for value, table in results]) for factor_name in factor_names}    # 安全率が、どこからどこまで動いたか
    smallest_text, largest_text = value_text(changed_name, results[0][0]), value_text(changed_name, results[-1][0])    # 試した値の範囲
    if smallest_text == largest_text:
        tried_text = f"{meaning}が {smallest_text} くらいのときしか、ほかの値に合いません。そのとき"
    else:
        tried_text = f"{meaning}を {smallest_text} から {largest_text} まで変えても"
    if typed_factors != []:                                            # 安全率を、数値で決めたとき
        typed_factor = typed_factors[0]
        return f"{tried_text}、安全率 {typed_factor} は {range_texts[typed_factor]} で、決めた {typed[typed_factor]:g} になりません。"
    factors_text = "、".join(f"{factor_name} が {range_texts[factor_name]}" for factor_name in factor_names)             # 例：S が 2.07、S_f が 0.799
    if all(meets_targets(table, targets) for value, table in results):
        return f"{tried_text}、安全率は、{factors_text} で、いつも目標以上です。ちょうど目標になる値は無いので、好きな値に決めてください。"
    targets_text = "、".join(f"{factor_name} は {targets[factor_name]:g} 以上" for factor_name in factor_names)           # 例：S は 2 以上、S_f は 1.5 以上
    return f"{tried_text}、安全率は、{factors_text} にしかならず、目標（{targets_text}）に届きません。"


def find_alternatives(parts, targets, usual_values):
    """知りたい値を1つだけ、別の値に替えれば計算できる組み合わせを探して、[やめる変数名, 求める変数名, 結果の表] のリストを返す（多くても3つ）"""
    unknown_names = list_unknowns(parts)
    other_names = [variable_name for variable_name in ADJUSTED_ORDER if variable_name in unknown_names]
    added_names = ["l", "delta", "F", "h", "d", "w", "t_w", "N"]       # 代わりに求める値を、試す順に並べる（計算できることの多いものから）
    if len(other_names) == 1:                                          # 力とたわみの両方が決まっているときは、まず、そのどちらかを試す
        added_names = ["F", "delta", "l", "h", "d", "w", "t_w"]
    alternatives = []
    for removed_name in reversed(other_names):                         # 後ろにある方から、替えてみる
        for added_name in added_names:
            if added_name not in usual_values or added_name in unknown_names or len(alternatives) == 3:
                continue
            unknown = [part_variables[removed_name] for figure, part_equations, part_variables, part_function in parts if removed_name in part_variables][0]    # やめる値に書いてあった unknown
            try:
                table = calculate_for_targets(change_values(parts, {removed_name: usual_values[removed_name], added_name: unknown}), targets)
            except ValueError:                                         # これに替えても、計算できない
                continue
            new_names = [variable_name for variable_name in [*other_names, added_name] if variable_name not in [removed_name, "N"]]
            answer_ratios = [table.loc[variable_name, "値"]/usual_values[variable_name] for variable_name in new_names]
            if min(answer_ratios) < 0.05 or max(answer_ratios) > 20 or table.loc["N", "値"] < 1000:    # だいたいの大きさと、けたが違いすぎる答えと、回数が少なすぎる答え（S-N曲線が当てにならない）は、すすめない
                continue
            alternatives.append([removed_name, added_name, table])
    return alternatives
