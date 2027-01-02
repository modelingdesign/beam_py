"""数値を、読みやすい文字に直す（結果の表示、グラフ、操作画面で使う）"""
import math                                       # 桁数の計算と、切り上げ、切り捨てに使う
from tawami.variables import VARIABLE_INFO        # 変数の単位と意味


def count_text(count):
    """回数を、読みやすい文字にする（例：1000000 → 100万回）"""
    if count >= 1e8:
        return f"{round(count/1e8, 1):,g}億回"      # 「,」：3桁ごとに区切る。「g」：小数点の後ろの、要らない 0 を出さない
    if count >= 1e4:
        return f"{round(count/1e4, 1):,g}万回"
    return f"{count:,.0f}回"                        # 「.0f」：小数点より下を出さない


def number_text(number):
    """有効数字4桁の文字にする（1830000 が 1.83e+06 とならないように、桁を省かずに書く）"""
    rounded_number = float(f"{number:.4g}")
    return f"{rounded_number:.10g}"


def unit_text(variable_name):
    """単位を、読みやすい文字に直す（例：[mm^4] → [mm⁴]。単位の無い安全率などは、何も書かない）"""
    unit = VARIABLE_INFO[variable_name][0]
    return unit.replace("^2", "²").replace("^3", "³").replace("^4", "⁴").replace("*", "·").replace("[-]", "")


def value_text(variable_name, value):
    """値を「0.7 [mm]」のような、単位の付いた文字にする（回数は「100万回」の形にする）"""
    if variable_name == "N":
        return count_text(value)
    return f"{number_text(value)} {unit_text(variable_name)}"


def round_safely(number, direction):
    """有効数字3桁に丸める（目標を下回らないように、「以上」なら切り上げ、「以下」なら切り捨てる）"""
    digits = 2 - math.floor(math.log10(number))              # 小数点より下に残す桁数（例：20.42 なら 1、0.3777 なら 3）
    if direction == "以上":
        return round(math.ceil(number*10**digits)/10**digits, 10)    # ceil：切り上げ。round：0.30000000000000004 のような端数を消す
    return round(math.floor(number*10**digits)/10**digits, 10)       # floor：切り捨て


def factor_text(safety_factor):
    """安全率を、有効数字3桁の文字にする（1.996 が「2」と出て、目標に届いたように見えないように、切り捨てる）"""
    return f"{round_safely(safety_factor*(1 + 1e-9), '以下'):g}"      # 1 + 1e-9：ちょうど 2.07 のときに、計算の端数のせいで 2.06 にならないように、ほんの少しだけ大きくする


def change_text(power):
    """値を1割増やしたときの、安全率の変わり方を「+21 [%]」の形の文字にする（power：安全率が、その値の何乗に比例するか）"""
    change = round(100*(1.1**power - 1))
    if change == 0:
        return "変わらない"
    return f"{change:+d} [%]"                                 # +：プラスのときも、符号を付ける
