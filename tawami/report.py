"""計算して、結果を文字で表示する（答え、判定、直し方、強くする向き）"""
import pandas                                                                # 結果を表にするライブラリ
from tawami.advice import calculate_for_targets, judge_beam, find_cautions, meets_targets    # 計算、判定、注意
from tawami.advice import find_powers, find_limits, find_proportion, explain_direction       # 直し方と、強くする向き
from tawami.solver import list_unknowns                                      # 知りたい値の名前を返す関数
from tawami.texts import change_text, value_text                             # 安全率の変わり方と、値を、読みやすい文字にする関数
from tawami.trouble import explain_trouble                                   # 計算できない理由を調べる関数
from tawami.variables import VARIABLE_INFO                                   # 変数の単位と意味


def show_result(table, answer_names):
    """表示だけをする（計算はしない）。calculate_beam が返した、結果の表と、答えの変数名のリストを渡す"""
    print(table)                                                             # 全部の変数の表
    print("\n" + "="*60 + "\n【答え】")                                      # 答えがすぐ見つかるように、線で区切る（"="*60：= を60個並べる）
    print(table.loc[answer_names])                                           # 答えの行だけを取り出す
    print("="*60 + "\n")


def power_text(variable_powers):
    """[["sigma_B", 1], ["l", 2]] を「sigma_B * l^2」の形の文字にする"""
    return " * ".join(variable_name if power == 1 else f"{variable_name}^{power}" for variable_name, power in variable_powers)    # join：間に「 * 」をはさんで、1つの文字につなぐ


def show_advice(parts, table, targets):
    """判定、注意、直し方、強くする向きを表示する（parts：並べた関数のリスト、targets：安全率の目標）"""
    heading, explanation = judge_beam(table, targets)
    print(f"【判定】{heading}\n{explanation}")
    for caution in find_cautions(parts, table):
        print(f"注意：{caution}ので、計算と実物の差が大きくなります。")

    # 直し方：値ごとに、1割増やしたときの安全率の変わり方と、目標を満たす限界の値を、表にする
    powers = find_powers(parts, table)
    limits = find_limits(parts, table, powers, targets)
    rows = pandas.DataFrame(columns=["1割増やしたときの安全率", "目標を満たす値", "意味"])
    for variable_name, power in powers.items():
        if variable_name == "E":                                             # 弾性率は、材料で決まっていて、それだけを変えることはできないので、表には出さない
            continue
        limit_text = "-"                                                     # その値だけを変えても、目標を満たせないとき
        if variable_name in limits:
            limit, direction, limit_table = limits[variable_name]
            limit_text = f"{value_text(variable_name, limit)} {direction}"   # 例：13.7 [mm] 以上
        rows.loc[variable_name] = [change_text(power), limit_text, VARIABLE_INFO[variable_name][1]]
    title = "変えてよい範囲" if meets_targets(table, targets) else "直し方"
    targets_text = "、".join(f"{factor_name} は {target:g} 以上" for factor_name, target in targets.items() if factor_name in table.index)
    print(f"\n【{title}】どれか1つを変えて、安全率の目標（{targets_text}）を満たす値\n{rows}")
    if limits == {}:
        print("1つだけを変えても、目標は満たせません。2つ以上を変えるか、材料を替えてください。")

    # 強くする向き：どういう梁ほど壊れにくいかと、その理由の式
    print(f"\n【強くする向き】{explain_direction(parts)}")
    proportion = find_proportion(parts, powers)
    if proportion is not None:
        above, below = proportion
        print(f"安全率は、{power_text(above)} / ({power_text(below)}) に比例します。\n「/」の前の値は、増やすと強くなり、後ろの値は、増やすと弱くなります。")
        if ["Z", 1] in above:                                                # 断面の寸法の代わりに、途中の値で書いたとき
            print("Z は断面係数で、断面が厚いほど大きくなります。")
        if ["e", 1] in below:
            print("e は、中立軸から遠い方の端までの距離で、断面が薄いほど小さくなります。")


def solve_beam(*parts, target_S=2, target_S_f=1.5, show_figure=True):
    """計算と表示の両方をする。結果の表を返す（target_S、target_S_f：安全率の目標。show_figure=False なら模式図を表示しない）"""
    if show_figure:                                                          # 模式図は、計算がエラーで止まっても見えるように、先に表示する
        for figure, part_equations, part_variables, part_function in parts:  # 関数1つ分ずつ取り出す（ここで使うのは figure だけ）
            print(figure)
    targets = {"S": target_S, "S_f": target_S_f}
    try:
        table = calculate_for_targets(parts, targets)                        # 計算する
    except ValueError as error:                                              # 計算できないときは、理由を調べて、エラーの文に足す
        raise ValueError(f"{error}\n{explain_trouble(parts, targets, {})}".strip()) from None    # from None：元のエラーは、くり返して出さない。strip：理由が無いときに残る、最後の改行を取る
    show_result(table, list_unknowns(parts))                                 # 結果の表と答えを表示する
    if "S" in table.index:                                                   # 応力の関数を並べたときは、判定と直し方も表示する
        show_advice(parts, table, targets)
    return table                                                             # result = solve_beam(…) とすれば、result.loc["F", "値"] で数値を取り出せる
