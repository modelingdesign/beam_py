"""連立方程式を解いて、結果を表にする"""
import inspect                               # 関数の引数の名前を調べるために使う
import numbers                               # 値が数値かどうかを調べるために使う
import threading                             # 同時に動く計算に、順番待ちをさせるために使う
import pandas                                # 結果を表にするライブラリ
import sympy                                 # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from tawami.sections import inverted_u_shape, i_shape, h_shape, c_shape    # 板が2枚ずつある断面の関数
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


def list_unknowns(parts):
    """知りたい値（unknown を書いた変数）の名前を、リストで返す（例：["F", "S", "S_f"]。parts：rectangle(…) などの関数を並べたリスト）"""
    unknown_names = []
    for figure, part_equations, part_variables, part_function in parts:       # 関数1つ分ずつ取り出す
        unknown_names += [variable_name for variable_name, value in part_variables.items() if "unknown" in str(value)]
    return unknown_names


def count_unknowns(parts):
    """unknown が、いくつあるかを返す（正方形のように、同じ unknown1 を2か所に書いたときは、1つと数える）"""
    unknown_texts = set()                                                     # 同じものが1つにまとまる集合
    for figure, part_equations, part_variables, part_function in parts:       # 関数1つ分ずつ取り出す
        unknown_texts.update(str(value) for value in part_variables.values() if "unknown" in str(value))
    return len(unknown_texts)


def typed_values(parts):
    """関数に数値で書いた値を、{変数名: 数値} の辞書で返す（例：{"w": 5, "h": 0.7, "E": 2300, …}）"""
    values = {}
    for figure, part_equations, part_variables, part_function in parts:       # 関数1つ分ずつ取り出す
        for argument_name in inspect.signature(part_function).parameters:     # 関数の引数の名前を、1つずつ取り出す（rectangle なら、w と h）
            if isinstance(part_variables[argument_name], numbers.Number):     # unknown1 などを書いた引数は、数値ではないので、飛ばす
                values[argument_name] = part_variables[argument_name]
    return values


def check_positive(values):
    """0 以下の値があれば、直し方の文を出して止める（values：{変数名: 数値} の辞書）"""
    for variable_name, value in values.items():
        if value <= 0:
            raise ValueError(f"{VARIABLE_INFO[variable_name][1]} {variable_name} には、0 より大きい数値を書いてください。")


def check_sizes(functions, values):
    """穴や板の厚みが大きすぎて、断面の形にならなければ、直し方の文を出して止める（functions：並べた関数のリスト。values：{変数名: 数値} の辞書か、結果の表の「値」の列）"""
    flat_count = 2 if i_shape in functions or c_shape in functions else 1                       # 横の板の枚数
    wall_count = 2 if inverted_u_shape in functions or h_shape in functions else 1              # 縦の板の枚数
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


def calculate_beam(*parts):                                      # *parts：rectangle(…) などを、いくつ渡しても、まとめて parts に入る
    """計算だけをする（表示はしない）。断面、梁、応力、疲労の関数が返した式を、連立方程式として解き、結果の表と、知りたい値の変数名のリストを返す"""
    # 1. それぞれの関数が返した「式、変数」を取り出して、1つにまとめる
    equations = []                                               # 全部の式を入れるリスト
    variables = {}                                               # 全部の変数を入れる辞書
    functions = []                                               # 並べた関数を入れるリスト
    for figure, part_equations, part_variables, part_function in parts:    # 関数1つ分ずつ取り出す（模式図の figure は、計算には使わない）
        equations.extend(part_equations)                         # 式を後ろに足す
        variables.update(part_variables)                         # 変数を後ろに足す
        functions.append(part_function)

    # 2. 連立方程式を解く（使えない値が書いてあれば、先に知らせて止まる）
    check_positive(typed_values(parts))
    check_sizes(functions, typed_values(parts))
    solved = solve_equations(equations)

    # 3. 結果を、1行に1変数の表にする
    table = pandas.DataFrame(columns=["値", "単位", "意味"])     # 空の表
    for variable_name, value in variables.items():               # 変数名と値を1組ずつ取り出す
        number = float(sympy.sympify(value).subs(solved))        # unknown1 や I を、求めた数値に置き換える（sympify：SymPy の数に直す）
        table.loc[variable_name] = [number] + VARIABLE_INFO[variable_name]   # [値, 単位, 意味] の1行を、表に足す
    check_sizes(functions, table["値"])                          # 求めた寸法も、断面の形になるかを確かめる
    return table, list_unknowns(parts)


def change_values(parts, new_values):
    """並べた関数を、いくつかの値だけを替えて、作り直す（new_values：{変数名: 新しい値}。並べた関数に無い変数は、無視する）"""
    new_parts = []
    for figure, part_equations, part_variables, part_function in parts:       # 関数1つ分ずつ取り出す
        # もう一度呼ぶときに書く引数を、{引数の名前: 値} の辞書にする（get：新しい値があれば使い、無ければ、今の値のままにする）
        arguments = {}
        for argument_name in inspect.signature(part_function).parameters:     # 関数の引数の名前（rectangle なら、w と h）
            arguments[argument_name] = new_values.get(argument_name, part_variables[argument_name])
        # 例：rectangle(w=5, h=0.8)（**：辞書の中身を、w=5, h=0.8 の形に直して渡す）
        new_parts.append(part_function(**arguments))
    return new_parts
