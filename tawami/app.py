"""操作画面（断面と支え方を選び、寸法と材料の値を入れると、壊れるかどうかと、直し方が出る）

リポジトリの一番上のフォルダで「python -m marimo run tawami/app.py」を実行すると、ブラウザで開く。
計算式は書かず、ほかのファイルの関数を呼ぶ。絵は pictures.py、判定と直し方は advice.py、グラフは plots.py、見た目の細かい指定は app.css にある。

marimo では、画面を @app.cell の付いた関数（セル）に分けて書く。セルの最後に書いた値が、画面に出る。
欄の値が変わると、それを使っているセルだけが、自動でもう一度動く。
セルの引数は、ほかのセルから受け取る変数を、return は、ほかのセルに渡す変数を表す。「_」で始まる変数は、そのセルの中だけで使う。
"""
import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    app_title="tawami｜梁の強度計算（曲げ応力、たわみ、安全率、疲労）1DCAE、Python",
    css_file="app.css",
)

with app.setup:    # ここで読み込んだものと、ここで決めた値は、下のどの関数でも使える
    import unicodedata                               # 全角の数字を、半角に直すために使う
    import marimo                                    # 画面を作るライブラリ
    import tawami                                    # 断面、支え方、疲労の関数
    from tawami import advice, pictures, plots       # 判定と直し方、絵、グラフ
    from tawami.materials import MATERIALS           # 材料の代表値
    from tawami.variables import VARIABLE_INFO, unknown1, unknown2, unknown3    # 変数の単位と意味、知りたい値に書く変数

    # 断面を選ぶボタン：{絵と名前: [断面の関数, {寸法の変数名: 欄に最初に入れておく値}]}
    SECTIONS = {
        pictures.RECTANGLE + "長方形": [tawami.rectangle, {"w": 5, "h": 0.7}],
        pictures.HOLLOW_RECTANGLE + "中空長方形": [tawami.hollow_rectangle, {"w": 5, "h": 2, "w_in": 3, "h_in": 1}],
        pictures.CIRCLE + "円形": [tawami.circle, {"d": 1.5}],
        pictures.HOLLOW_CIRCLE + "中空円形": [tawami.hollow_circle, {"d": 2, "d_in": 1}],
    }
    # 支え方を選ぶボタン：{絵と名前: [支え方の関数, 欄は無いので、空の辞書]}
    SUPPORTS = {
        pictures.FIXED_FREE + "片持ち梁<small>片方だけを固定</small>": [tawami.fixed_free, {}],
        pictures.SUPPORTED_SUPPORTED + "両端単純支持梁<small>両端を載せるだけ</small>": [tawami.supported_supported, {}],
        pictures.FIXED_FIXED + "両端固定梁<small>両端を固定</small>": [tawami.fixed_fixed, {}],
    }
    # 押し方を選ぶボタン：{文字: [計算で求める値の変数名, {先に決まっている値の変数名: 欄に最初に入れておく値}]}
    LOADS = {
        "たわみ量が決まっている（ボタンなど）": ["F", {"delta": 2}],
        "押す力が決まっている（棚など）": ["delta", {"F": 1}],
    }
    # くり返し方：{materials.py で使う名前: 疲労の関数}
    FATIGUES = {"one_way": tawami.fatigue_one_way, "two_way": tawami.fatigue_two_way}


@app.function
def make_inputs(first_values):
    """数字を打つ欄を、まとめて作る（first_values：{変数名: 最初に入れておく値}）"""
    inputs = {}
    for variable_name, first_value in first_values.items():
        unit, meaning = VARIABLE_INFO[variable_name]
        symbol = variable_name.replace("delta", "δ").replace("sigma", "σ")    # プログラムの変数名を、解説と同じ記号に直す
        inputs[variable_name] = marimo.ui.text(value=f"{first_value}", label=f"{meaning} {symbol} {unit}", debounce=600)    # 打つのをやめて0.6秒たつと、計算に反映する
    return marimo.ui.dictionary(inputs)


@app.function
def show_inputs(inputs):
    """make_inputs で作った欄を、横に並べる（入りきらなければ、次の行に送る）"""
    return marimo.hstack(list(inputs.elements.values()), justify="start", wrap=True, gap=1)


@app.function
def make_tabs(choices):
    """1つを選ぶボタンと、選んだボタンの下に出る欄を作る（choices：上の SECTIONS などの辞書）"""
    inputs = {}
    for button in choices:
        inputs[button] = make_inputs(choices[button][1])
    inputs = marimo.ui.dictionary(inputs)
    contents = {}
    for button in choices:
        contents[button] = show_inputs(inputs[button])
    return marimo.ui.tabs(contents), inputs


@app.function
def read_number(text, meaning):
    """欄に打たれた文字を、数値に直す（読めなければ、直し方を書いて止める。meaning：直し方の文に出す、欄の名前）"""
    try:
        number = float(unicodedata.normalize("NFKC", text))    # 全角の「０．７」も読めるように、半角の「0.7」に直してから、数値にする
    except ValueError:
        raise ValueError(f"「{meaning}」には、数字だけを書いてください（例：0.7）。") from None
    if not 0 < number < float("inf"):                          # float("inf")：無限大（けたの多すぎる数字を打つと、こうなる）
        raise ValueError(f"「{meaning}」には、0 より大きい数字を書いてください。")
    return number


@app.function
def read_numbers(inputs):
    """make_inputs で作った欄の文字を数値に直して、{変数名: 数値} の辞書で返す"""
    numbers = {}
    for variable_name, text in inputs.value.items():
        numbers[variable_name] = read_number(text, VARIABLE_INFO[variable_name][1])
    return numbers


@app.function
def value_text(variable_name, table):
    """計算した表から値を1つ取り出して、単位の付いた文字にする（有効数字3桁。例：1.83e+03 とならないように、1830 [MPa] と書く）"""
    three_digits = float(f"{table.loc[variable_name, '値']:.3g}")
    return f"{three_digits:.10g} {VARIABLE_INFO[variable_name][0]}"


@app.function
def show_result(variable_name, table):
    """計算結果を1つ、枠に入れて大きく出す"""
    return marimo.stat(label=VARIABLE_INFO[variable_name][1], value=value_text(variable_name, table), caption=" ", bordered=True)


@app.function
def show_safety_factor(variable_name, table, targets):
    """安全率を1つ、目標に届いているかの印と一緒に、枠に入れて大きく出す"""
    safety_factor, target = table.loc[variable_name, "値"], targets[variable_name]
    mark = "○" if safety_factor >= target else "×"
    return marimo.stat(
        label=f"{VARIABLE_INFO[variable_name][1]} {variable_name}",
        value=f"{advice.round_safely(safety_factor, '以下'):g}",       # 1.996 が「2」と出て、目標に届いたように見えないように、切り捨てる
        caption=f"{mark} 目標は {target:g} 以上", bordered=True,
    )


@app.cell
def _():
    marimo.md("""
    # tawami　梁の強度チェック
    部品を1本の梁に見立てて、壊れないかを計算します。形や数字を変えると、結果もすぐに変わります。
    """)
    return


@app.cell
def _():
    # 入力欄を作る（画面に並べるのは、下のセル）
    section_tabs, size_inputs = make_tabs(SECTIONS)                    # 1. 断面の形と、寸法
    support_tabs, no_inputs = make_tabs(SUPPORTS)                      # 2. 支え方（選んだ後に出る欄は無い）
    length_inputs = make_inputs({"l": 15})                             #    長さ
    load_tabs, load_inputs = make_tabs(LOADS)                          #    たわみ量か、押す力
    material_choice = marimo.ui.dropdown(options=MATERIALS, value="ABS樹脂", allow_select_none=False)    # 3. 材料。選ぶと、その材料の値の辞書が .value に入る
    use_choice = marimo.ui.radio(                                      # 4. 使い方。選ぶと、one_way か two_way が .value に入る
        options={"片側だけに押す（片振り。ボタンなど）": "one_way", "反対側にも、同じだけ押す（両振り。レバーなど。往復で1回）": "two_way"},
        value="片側だけに押す（片振り。ボタンなど）",
    )
    count_input = marimo.ui.text(value="100", label="くり返す回数 [万回]", debounce=600)
    return count_input, length_inputs, load_inputs, load_tabs, material_choice, section_tabs, size_inputs, support_tabs, use_choice


@app.cell
def _(material_choice):
    # 材料の値の欄：選んだ材料の代表値を入れておく（材料を選び直すと、欄も作り直される）
    material_inputs = make_inputs({"E": material_choice.value["E"], "sigma_B": material_choice.value["sigma_B"]})
    target_inputs = make_inputs({"S": material_choice.value["target_S"], "S_f": 1.5})
    return material_inputs, target_inputs


@app.cell
def _(material_choice, use_choice):
    # S-N曲線の係数の欄：使い方に合わせて、片振り用か両振り用の値を入れておく
    a, b = material_choice.value[use_choice.value]
    fatigue_inputs = make_inputs({"a": a, "b": b})
    return (fatigue_inputs,)


@app.cell
def _(count_input, fatigue_inputs, length_inputs, load_tabs, material_choice, material_inputs, section_tabs, support_tabs, target_inputs, use_choice):
    # 入力欄を、4つのまとまりに分けて、画面に並べる（並べ方は、app.css の .blocks に書いてある）
    section_block = marimo.vstack([marimo.md("### 1　断面の形"), section_tabs])
    support_block = marimo.vstack([marimo.md("### 2　支え方と、押し方"), support_tabs, show_inputs(length_inputs), load_tabs])
    material_block = marimo.vstack([
        marimo.md("### 3　材料"), material_choice, show_inputs(material_inputs),
        marimo.md(f"<small>材料を選ぶと、目安の値が入ります。使う銘柄の値が分かるときは、直してください。{material_choice.value['note']}</small>"),
        marimo.accordion({"疲労の係数と、安全率の目標を直す": marimo.vstack([show_inputs(fatigue_inputs), marimo.md("安全率の目標"), show_inputs(target_inputs)])}),
    ])
    use_block = marimo.vstack([marimo.md("### 4　使い方"), use_choice, count_input])
    marimo.Html(f'<div class="blocks"><div>{section_block}</div><div>{support_block}</div><div>{material_block}</div><div>{use_block}</div></div>')
    return


@app.cell
def calculation(count_input, fatigue_inputs, length_inputs, load_inputs, load_tabs, material_inputs, section_tabs, size_inputs, support_tabs, target_inputs, use_choice):
    # 欄の値を集めて、計算する。読めない値があれば、直し方を出して、ここで止める（下のセルも動かない）
    problem = ""
    try:
        design = {                                                     # 辞書の形の説明は、advice.py の最初にある（「**」：辞書の中身を、ここに足す）
            "section": SECTIONS[section_tabs.value][0], "sizes": read_numbers(size_inputs[section_tabs.value]),
            "support": SUPPORTS[support_tabs.value][0], **read_numbers(length_inputs),
            LOADS[load_tabs.value][0]: unknown1, **read_numbers(load_inputs[load_tabs.value]),    # たわみ量と押す力の、片方が知りたい値、もう片方が決まっている値になる
            **read_numbers(material_inputs),
            "fatigue": FATIGUES[use_choice.value], **read_numbers(fatigue_inputs), "N": 10000*read_number(count_input.value, "くり返す回数"),
        }
        targets = read_numbers(target_inputs)
        problem = advice.size_problem(design["sizes"])
    except ValueError as error:
        problem = f"{error}"
    if problem == "":
        try:
            table = advice.calculate_design(design, S=unknown2, S_f=unknown3)
            limits = advice.find_limits(design, targets["S"], targets["S_f"])
        except (ValueError, OverflowError):                            # 数字が極端に大きいか小さいと、答えが見つからないか、計算できる桁数を超える
            problem = "この値では、計算できません。けたの違う数字が無いか、見直してください。"
    marimo.stop(problem != "", marimo.callout(marimo.md(f"## 入力を確かめてください\n{problem}"), kind="warn"))
    return design, limits, table, targets


@app.cell
def judgment(design, table, targets):
    # 判定（このセルと1つ前のセルに、名前を付けているのは、画面の下に隠れないように、app.css で位置を決めるため）
    color, heading, explanation = advice.judge(design, table, targets["S"], targets["S_f"])
    marimo.callout(marimo.md(f"# {heading}\n{explanation}"), kind=color)
    return (color,)


@app.cell
def _(color, limits, load_tabs):
    # 直し方：値を1つだけ変えて、安全率の目標を満たす限界の値を、表にする
    solved_name = LOADS[load_tabs.value][0]                            # 寸法と一緒に変わる値の変数名（押す力か、たわみ量）
    if color == "success":                                             # もう目標を満たしているなら、直し方ではなく、余裕を示す
        advice_title = "変えてよい範囲（どれか1つを変えるとき）"
    else:
        advice_title = "直し方（どれか1つを変える）"
    advice_lines = [f"| 変える所 | 目標を満たす値 | そのときの{VARIABLE_INFO[solved_name][1]} |", "| :-- | :-- | :-- |"]
    for _variable_name, _limit, _direction, _limit_table in limits:    # 表を、1行ずつ書く
        advice_lines.append(f"| {VARIABLE_INFO[_variable_name][1]} | **{value_text(_variable_name, _limit_table)} {_direction}** | {value_text(solved_name, _limit_table)} |")
    advice_table = "\n".join(advice_lines)                             # 行と行の間に改行を入れて、1つの文字にまとめる
    if solved_name == "F":
        advice_note = "たわみ量が決まっている梁は、長く、薄くするほど、壊れにくくなります。厚くすると、逆に壊れやすくなります。"
    else:
        advice_note = "押す力が決まっている梁は、短く、厚くするほど、壊れにくくなります。"
    marimo.md(f"### {advice_title}\n\n{advice_table}\n\n{advice_note}")
    return


@app.cell
def _(table, targets):
    # 主な計算結果（並べ方は、app.css の .results に書いてある）
    results = [
        show_result("F", table), show_result("delta", table), show_result("sigma", table),
        show_safety_factor("S", table, targets), show_safety_factor("S_f", table, targets),
    ]
    results_html = "".join(result.text for result in results)          # 枠を1つずつ取り出して、つなげる
    marimo.Html(f'<div class="results">{results_html}</div>')
    return


@app.cell
def _():
    # グラフを選ぶボタン（中身は空にして、選んだグラフは、一番下のセルで作る）
    graph_tabs = marimo.ui.tabs({"梁の図と、かかる力": "", "寸法を変えたときの安全率": "", "修正グッドマン線図": "", "S-N曲線": "", "計算した値": ""})
    graph_tabs
    return (graph_tabs,)


@app.cell
def _(load_tabs, section_tabs):
    # 「寸法を変えたときの安全率」のグラフで、変える所を選ぶボタン（断面の寸法、長さ、たわみ量か押す力）
    dimension_options = {}                                             # {ボタンの文字: 変数名}
    for _variable_name in [*SECTIONS[section_tabs.value][1], "l", *LOADS[load_tabs.value][1]]:    # 「*」：辞書の変数名を、1つずつ並べる
        dimension_options[VARIABLE_INFO[_variable_name][1]] = _variable_name
    dimension_choice = marimo.ui.radio(options=dimension_options, value="梁の長さ", inline=True, label="変える所：")
    return (dimension_choice,)


@app.cell
def _(design, dimension_choice, graph_tabs, limits, table, targets):
    # 選んだグラフだけを作る
    if graph_tabs.value == "梁の図と、かかる力":
        graph = plots.plot_beam_forces(table, design["support"])
    elif graph_tabs.value == "寸法を変えたときの安全率":
        dimension_tables = advice.calculate_dimension_range(design, dimension_choice.value, limits)
        graph = plots.plot_safety_factors(dimension_tables, dimension_choice.value, targets["S"], targets["S_f"])
        graph = plots.mark_current_dimension(graph, table.loc[dimension_choice.value, "値"])
    elif graph_tabs.value == "修正グッドマン線図":
        graph = plots.plot_goodman(table)
    elif graph_tabs.value == "S-N曲線":
        graph = plots.plot_sn_curve(table)
    else:
        graph = None                                                   # 「計算した値」には、グラフが無い

    # 画面に出す
    if graph is None:
        graph_parts = [marimo.md(table.to_html())]                     # 結果の表
    else:                                                              # 題名は、狭い画面でも切れないように、グラフから出して、文章として書く
        graph_parts = [marimo.md(f"**{graph.layout.title.text}**<br>{graph.layout.title.subtitle.text}"), graph]
        graph.update_layout(title_text="", title_subtitle_text="", margin_t=30, font_size=14, dragmode=False)    # dragmode=False：指でなぞったときに、拡大せずに画面を送る
    if graph_tabs.value == "寸法を変えたときの安全率":
        graph_parts = [dimension_choice, *graph_parts]                 # グラフの上に、変える所を選ぶボタンを置く
    marimo.vstack(graph_parts)
    return


@app.cell
def _():
    marimo.md("""
    ---
    計算結果は目安です。角に集まる応力や、温度の影響は、計算に入っていません。
    疲労の計算は、くり返す回数が1万回から100万回くらいの範囲を外れると、誤差が大きくなります。最後は、試作品で確かめてください。

    計算の考え方と、材料の値の出典は、[解説](https://github.com/modelingdesign/tawami/blob/main/docs/1_overview.md) にあります。
    """)
    return


if __name__ == "__main__":
    app.run()
