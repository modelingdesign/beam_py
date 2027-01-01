"""連立方程式を解いて、結果を表示する"""
import threading                             # 同時に動く計算に、順番待ちをさせるために使う
import pandas                                # 結果を表にするライブラリ
import sympy                                 # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from tawami.variables import VARIABLE_INFO   # 結果の表に出す、変数の単位と意味

pandas.options.display.float_format = "{:.4g}".format      # 表の数値を、有効数字4桁で表示する
pandas.options.display.unicode.east_asian_width = True     # 日本語があっても、表の列をそろえる

SOLVING_LOCK = threading.Lock()                            # 順番待ちの鍵。鍵を取った計算が終わるまで、ほかの計算は待つ
START_POWERS = [0, 1, -1]                                  # 答えを探し始める値が「10 の何乗」か（1、10、0.1 の順に試す）


def solve_equations(equations):
    """連立方程式を数値で解き、それぞれの変数が「10 の何乗」かを辞書で返す"""
    symbols = set()                                              # 求める変数を入れる集合（同じ変数は1つにまとまる）
    zero_equations = []                                          # 「○ = 0」の形に直した式を入れるリスト
    for equation in equations:                                   # 式を1本ずつ取り出して
        symbols.update(equation.free_symbols)                    # 式に残っている変数を集める
        zero_equations.append(sympy.log(equation.lhs/equation.rhs))   # 左辺と右辺が同じなら、log(1) = 0 になる
    if len(symbols) != len(equations):                           # 式と同じ数だけしか、変数は求められない
        raise ValueError(f"式が {len(equations)} 本で、求める変数が {len(symbols)} 個です。同じ数になるように、unknown の数を見直してください")
    for start_power in START_POWERS:                             # 探し始める値を変えながら、答えが見つかるまで試す
        try:
            with SOLVING_LOCK:                                   # 1つずつ解く（操作画面を2つ開いて、nsolve が同時に動くと、計算の桁数の設定が混ざって、終わらなくなることがある）
                return sympy.nsolve(zero_equations, list(symbols), [start_power]*len(symbols), dict=True)[0]   # dict=True：答えを辞書で受け取る
        except Exception:                                        # 見つからなければ、次の値から探し直す
            continue
    raise ValueError("答えが見つかりません。0 や実現できない数値が無いか、知りたい値の選び方がそれでよいかを見直してください")


def calculate_beam(*parts):                                      # *parts：rectangle(…) などを、いくつ渡しても、まとめて parts に入る
    """計算だけをする（表示はしない）。断面、梁、応力、疲労の関数が返した式を、連立方程式として解き、結果の表と、答えの変数名のリストを返す"""
    # 1. それぞれの関数が返した「式、変数」を取り出して、1つにまとめる
    equations = []                                               # 全部の式を入れるリスト
    variables = {}                                               # 全部の変数を入れる辞書
    for figure, part_equations, part_variables in parts:         # 関数1つ分ずつ取り出す（模式図の figure は、計算には使わない）
        equations.extend(part_equations)                         # 式を後ろに足す
        variables.update(part_variables)                         # 変数を後ろに足す

    # 2. 連立方程式を解く
    solved = solve_equations(equations)

    # 3. 結果を、1行に1変数の表にする
    table = pandas.DataFrame(columns=["値", "単位", "意味"])     # 空の表
    answer_names = []                                            # 答えの変数名を入れるリスト（例：["F", "S"]）
    for variable_name, value in variables.items():               # 変数名と値を1組ずつ取り出す
        number = float(sympy.sympify(value).subs(solved))        # unknown1 や I を、求めた数値に置き換える（sympify：SymPy の数に直す）
        table.loc[variable_name] = [number] + VARIABLE_INFO[variable_name]   # [値, 単位, 意味] の1行を、表に足す
        if "unknown" in str(value):                              # unknown を書いた変数なら、名前を控えておく
            answer_names.append(variable_name)
    return table, answer_names


def show_result(table, answer_names):
    """表示だけをする（計算はしない）。calculate_beam が返した、結果の表と、答えの変数名のリストを渡す"""
    print(table)                                                 # 全部の変数の表
    print("\n" + "="*60 + "\n【答え】")                          # 答えがすぐ見つかるように、線で区切る（"="*60：= を60個並べる）
    print(table.loc[answer_names])                               # 答えの行だけを取り出す
    print("="*60 + "\n")


def solve_beam(*parts, show_figure=True):
    """計算と表示の両方をする。結果の表を返す（show_figure=False なら模式図を表示しない）"""
    if show_figure:                                              # 模式図は、計算がエラーで止まっても見えるように、先に表示する
        for figure, part_equations, part_variables in parts:     # 関数1つ分ずつ取り出す（ここで使うのは figure だけ）
            print(figure)
    table, answer_names = calculate_beam(*parts)                 # 計算する（*parts：まとめたものを、1つずつに戻して渡す）
    show_result(table, answer_names)                             # 結果の表と答えを表示する
    return table                                                 # result = solve_beam(…) とすれば、result.loc["F", "値"] で数値を取り出せる
