"""計算できないときに、理由と、どうすれば計算できるかを調べる（操作画面で使う）

値を少しずつ変えながら計算し直して、安全率や力が、どこからどこまで動くのかを見る。
design には、advice.py の最初に書いてある形の辞書に、安全率の "S" と "S_f" も足して渡す。「求める」を付けた値にも、unknown1 ではなく、欄に残っている数値を入れておく。
"""
from tawami.plots import count_text                              # 回数を、読みやすい文字にする関数
from tawami.screen import advice                                 # 答えの求め方
from tawami.screen.formulas import number_text, unit_text        # 数値と単位を、画面に出す文字にする関数
from tawami.variables import VARIABLE_INFO, unknown1, unknown2, unknown3    # 変数の単位と意味、知りたい値に書く変数


def value_text(variable_name, value):
    """値を「0.7 [mm]」のような、単位の付いた文字にする（回数は「100万回」の形にする）"""
    if variable_name == "N":
        return count_text(value)
    return f"{number_text(value)} {unit_text(variable_name)}"


def shape_error(design, values):
    """断面の形にならない寸法なら、その理由の文を返す（形になるなら、空の文字を返す。values：{変数名: 数値} の辞書か、結果の表の「値」の列）"""
    try:
        advice.check_sizes(design["section"], values)
    except ValueError as error:
        return f"{error}"
    return ""


def try_values(design, variable_name, solved_name):
    """値を1つだけ、断面の形になる範囲で、小さい方から大きい方まで変えて計算し、[変えた値, 結果の表] のリストを返す（solved_name：それに合わせて決まる変数名）"""
    possible_values = []
    for step in range(-200, 201):                                # 今の値の 1/100 倍から 100 倍まで、少しずつ変える
        value = design[variable_name]*10**(step/100)
        if shape_error(design, {**design, variable_name: value}) == "":
            possible_values.append(value)
    results = []
    for step in range(5):                                        # その中から、両端を含めて5つを、等しい間隔で選んで計算する
        value = possible_values[(len(possible_values) - 1)*step//4]
        try:
            table = advice.calculate_design({**design, variable_name: value, solved_name: unknown1}, S=unknown2, S_f=unknown3)
        except ValueError:                                       # この値では、答えが無い
            continue
        if shape_error(design, table["値"]) == "":
            results.append([value, table])
    return results


def explain_force_mismatch(design, unknown_name):
    """力とたわみの両方に数字が入っていて、計算が合わないときの理由を返す（合うときは、空の文字を返す。unknown_name：「求める」を付けた変数名）"""
    if unknown_name == "N":                                      # 回数を変えても、力とたわみの関係は変わらない
        force = advice.calculate_design({**design, "F": unknown1}, S=unknown2, S_f=unknown3).loc["F", "値"]    # 今の寸法で、決めた量だけたわませるのに必要な力
        return f"力とたわみの、両方に数字が入っています。今の寸法で {value_text('delta', design['delta'])} たわませるには、{value_text('F', force)} の力が要るので、「押す力」の欄の {value_text('F', design['F'])} と合いません。「押す力」か「押した所のたわみ」の、どちらかに「求める」を付けてください。"
    forces = [table.loc["F", "値"] for value, table in try_values(design, unknown_name, "F")]    # 寸法を変えたときの、必要な力
    if min(forces) <= design["F"] <= max(forces):                # 力は合わせられるので、原因は、力とたわみではない
        return ""
    if design["F"] < min(forces):
        limit_text = f"{value_text('F', min(forces))} より小さくなりません"
    else:
        limit_text = f"{value_text('F', max(forces))} より大きくなりません"
    return f"「{VARIABLE_INFO[unknown_name][1]}」をどう変えても、{value_text('delta', design['delta'])} たわませるのに必要な力は、{limit_text}。「押す力」の欄の {value_text('F', design['F'])} と合いません。"


def range_text(numbers):
    """安全率の範囲を「0.5 から 1.2」の形の文字にする（ほとんど同じなら、1つだけ書く）"""
    if max(numbers) < 1.01*min(numbers):
        return advice.factor_text(min(numbers))
    return f"{advice.factor_text(min(numbers))} から {advice.factor_text(max(numbers))}"


def explain_trouble(design, unknown_names, target_S, target_S_f):
    """計算できない理由を、画面に出す文にして返す（unknown_names：「求める」を付けた変数名のリスト。数字で決めた安全率は、入っていない）"""
    other_names = advice.without_factors(unknown_names)
    typed_names = [factor_name for factor_name in advice.FACTOR_NAMES if factor_name not in unknown_names]    # 数字で決めた安全率
    solved_name = other_names[0]                                                   # ほかの値に合わせて、最後に決まる変数名
    changed_name = other_names[1] if len(typed_names) == 2 else other_names[-1]    # 安全率に合わせて決める変数名（安全率を2つとも決めたときは、繰り返し回数が後ろに入るので、真ん中を見る）
    if solved_name not in ["F", "delta"]:                                          # 力とたわみの、両方に数字が入っているとき
        mismatch_text = explain_force_mismatch(design, solved_name)
        if mismatch_text != "" or len(other_names) == 1:
            return mismatch_text
    results = try_values(design, changed_name, solved_name)
    meaning = VARIABLE_INFO[changed_name][1]
    if results == []:
        return f"「{meaning}」をどう変えても、ほかの欄の数字に合いません。"
    if len(typed_names) == 2 and "N" not in other_names:                           # 安全率を2つとも決めて、回数も決まっているとき
        last_table = results[-1][1]
        matching_S_f = design["S"]*last_table.loc["S_f", "値"]/last_table.loc["S", "値"]    # S を決めたときの S_f（寸法を変えても、2つの比は変わらない）
        return f"材料と繰り返し回数が決まっていると、S を決めれば、S_f も決まります。S が {design['S']:g} のとき、S_f は {advice.factor_text(matching_S_f)} なので、欄に入れた {design['S_f']:g} にはなりません。「繰り返し回数」か、どちらかの安全率に、「求める」を付けてください。"

    S_text, S_f_text = range_text([table.loc["S", "値"] for value, table in results]), range_text([table.loc["S_f", "値"] for value, table in results])
    smallest_text, largest_text = value_text(changed_name, results[0][0]), value_text(changed_name, results[-1][0])    # 試した値の範囲
    if smallest_text == largest_text:
        tried_text = f"「{meaning}」が {smallest_text} くらいのときしか、ほかの欄の数字に合いません。そのとき"
    else:
        tried_text = f"「{meaning}」を {smallest_text} から {largest_text} まで変えても"
    if typed_names != []:                                                          # 安全率を、数字で決めたとき
        typed_name = typed_names[0]
        return f"{tried_text}、安全率 {typed_name} は {S_text if typed_name == 'S' else S_f_text} で、欄に入れた {design[typed_name]:g} になりません。"
    if min(table.loc["S", "値"]/target_S for value, table in results) >= 1 and min(table.loc["S_f", "値"]/target_S_f for value, table in results) >= 1:
        return f"{tried_text}、安全率は、S が {S_text}、S_f が {S_f_text} で、いつも目標以上です。ちょうど目標になる値は無いので、「求める」を外して、好きな数字を入れてください。"
    return f"{tried_text}、安全率は、S が {S_text}、S_f が {S_f_text} にしかならず、目標（S は {target_S:g} 以上、S_f は {target_S_f:g} 以上）に届きません。"


def find_alternatives(design, unknown_names, target_S, target_S_f):
    """「求める」を1つだけ、別の値に付け替えれば計算できる組み合わせを探して、[外す変数名, 付ける変数名, 結果の表] のリストを返す（多くても3つ）"""
    other_names = advice.without_factors(unknown_names)
    added_names = ["l", "delta", "F", "h", "d", "w", "t_w", "N"]                   # 付け替える先を、試す順に並べる（計算できることの多いものから）
    if len(other_names) == 1:                                                      # 力とたわみの両方に数字が入っているときは、まず、そのどちらかを試す
        added_names = ["F", "delta", "l", "h", "d", "w", "t_w"]
    alternatives = []
    for removed_name in reversed(other_names):                                     # 後ろにある方から、付け替えてみる
        for added_name in added_names:
            if added_name not in design or added_name in unknown_names or len(alternatives) == 3:
                continue
            new_names = [variable_name for variable_name in advice.UNKNOWN_ORDER if variable_name in [added_name, *unknown_names] and variable_name != removed_name]    # 付け替えた後に「求める」が付いている変数名
            try:
                new_design, table = advice.solve_design(design, new_names, target_S, target_S_f)
            except ValueError:                                                     # これに替えても、計算できない
                continue
            answer_ratios = [table.loc[variable_name, "値"]/design[variable_name] for variable_name in advice.without_factors(new_names) if variable_name != "N"]
            if min(answer_ratios) < 0.05 or max(answer_ratios) > 20 or table.loc["N", "値"] < 1000:    # 今の欄の数字と、けたが違いすぎる答えと、回数が少なすぎる答え（S-N曲線が当てにならない）は、すすめない
                continue
            alternatives.append([removed_name, added_name, table])
    return alternatives
