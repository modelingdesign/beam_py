"""操作画面（分かっている値に数字を入れ、知りたい値に「求める」のチェックを付けると、計算の式と答え、壊れるかどうか、直し方が出る）

リポジトリの一番上のフォルダで「python -m tawami」を実行すると、ブラウザで開く。
ここには、画面の並べ方だけを書く。数式は formulas.py、答えの求め方と判定は advice.py、絵は pictures.py、見た目の細かい指定は app.css、グラフは tawami/plots.py にある。

アドレスの後ろに「?lang=en」と付けて開くと、英語の画面になる。画面に出す文は、どれも日本語で書き、translate か show_text に渡す。
英語の画面では、渡した文が、english.py の対訳表で英語に替わる（文を足したり直したりしたら、対訳表にも書く。書き忘れは、tests/test_english.py が見つける）。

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
    from tawami import plots                         # グラフ
    from tawami.materials import MATERIALS           # 材料の代表値
    from tawami.screen import advice, english, formulas, pictures    # 判定と直し方、英語の対訳表、数式、絵
    from tawami.variables import VARIABLE_INFO, unknown1, unknown2, unknown3    # 変数の単位と意味、知りたい値に書く変数

    # 英語の画面かどうか：アドレスの後ろに「?lang=en」と付いていれば True（テストのように、画面を開かずに読み込んだときは、日本語にする）
    IN_ENGLISH = marimo.running_in_notebook() and marimo.query_params()["lang"] == "en"

    def translate(text):
        """画面に出す日本語の文を受け取り、英語の画面なら、英語に直して返す（日本語の画面なら、そのまま返す）"""
        if IN_ENGLISH:
            return english.to_english(text)
        return text

    # 断面を選ぶボタン：{絵と名前: [断面の関数, {寸法の変数名: 欄に最初に入れておく値}]}（長方形の値と、下の LOADS の値は、docs/examples/button.md の2節の例）
    SECTIONS = {
        pictures.section_button(pictures.RECTANGLE, translate("長方形")): [tawami.rectangle, {"w": 3.4, "h": 0.9}],
        pictures.section_button(pictures.HOLLOW_RECTANGLE, translate("中空長方形")): [tawami.hollow_rectangle, {"w": 5, "h": 2, "w_in": 3, "h_in": 1}],
        pictures.section_button(pictures.CIRCLE, translate("円形")): [tawami.circle, {"d": 1.5}],
        pictures.section_button(pictures.HOLLOW_CIRCLE, translate("中空円形")): [tawami.hollow_circle, {"d": 2, "d_in": 1}],
        pictures.section_button(pictures.ELLIPSE, translate("楕円形")): [tawami.ellipse, {"w": 3, "h": 1.5}],
        pictures.section_button(pictures.TRIANGLE, translate("三角形")): [tawami.triangle, {"w": 3, "h": 1.5}],
        pictures.section_button(pictures.TRAPEZOID, translate("台形")): [tawami.trapezoid, {"w": 3, "w_narrow": 2, "h": 1.5}],
        pictures.section_button(pictures.T_SHAPE, translate("T字形")): [tawami.t_shape, {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.8}],
        pictures.section_button(pictures.INVERTED_U_SHAPE, translate("逆U字形")): [tawami.inverted_u_shape, {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.8}],
        pictures.section_button(pictures.INVERTED_L_SHAPE, translate("逆L字形")): [tawami.inverted_l_shape, {"w": 6, "h": 2, "t_f": 0.8, "t_w": 0.8}],
        pictures.section_button(pictures.I_SHAPE, translate("I字形")): [tawami.i_shape, {"w": 4, "h": 3, "t_f": 0.8, "t_w": 0.8}],
        pictures.section_button(pictures.H_SHAPE, translate("H字形")): [tawami.h_shape, {"w": 4, "h": 3, "t_f": 0.8, "t_w": 0.8}],
        pictures.section_button(pictures.C_SHAPE, translate("コの字形")): [tawami.c_shape, {"w": 4, "h": 3, "t_f": 0.8, "t_w": 0.8}],
    }
    # 支え方を選ぶボタン：{絵と名前: 支え方の関数}
    SUPPORTS = {
        pictures.FIXED_FREE + translate("片持ち梁<small>片方を固定、先端に力</small>"): tawami.fixed_free,
        pictures.SUPPORTED_SUPPORTED + translate("両端単純支持梁<small>載せるだけ、中央に力</small>"): tawami.supported_supported,
        pictures.FIXED_FIXED + translate("両端固定梁<small>両端を固定、中央に力</small>"): tawami.fixed_fixed,
        pictures.FIXED_FREE_DISTRIBUTED + translate("片持ち梁<small>片方を固定、全体に力</small>"): tawami.fixed_free_distributed,
        pictures.SUPPORTED_SUPPORTED_DISTRIBUTED + translate("両端単純支持梁<small>載せるだけ、全体に力</small>"): tawami.supported_supported_distributed,
        pictures.FIXED_FIXED_DISTRIBUTED + translate("両端固定梁<small>両端を固定、全体に力</small>"): tawami.fixed_fixed_distributed,
    }
    # 回数は、けたが多くて打ち間違えやすいので、画面では [万回] で書く（英語では、[million cycles]：100万回）
    COUNT_UNIT = 1000000 if IN_ENGLISH else 10000
    # 長さ、たわみ、力、回数の欄に、最初に入れておく値（回数は、100万回）
    LOADS = {"l": 10, "delta": 0.7, "F": 1, "N": 1000000//COUNT_UNIT}
    # 力のかけ方：{materials.py で使う名前: 疲労の関数}
    FATIGUES = {"one_way": tawami.fatigue_one_way, "two_way": tawami.fatigue_two_way}


@app.function
def show_text(text):
    """文章を、画面に出せる形にする（「**」で囲んだ所は太字、「-」で始まる行は箇条書き、「$」で囲んだ所は数式になる）"""
    return marimo.md(translate(text))


@app.function
def make_inputs(first_values, tell_change):
    """数字を打つ欄を、まとめて作る（first_values：{変数名: 最初に入れておく値}、tell_change：欄の数字が変わったときに、marimo に呼んでもらう関数）"""
    inputs = {}
    for variable_name, first_value in first_values.items():
        inputs[variable_name] = marimo.ui.text(value=f"{first_value}", debounce=600, on_change=tell_change)    # 打つのをやめて0.6秒たつと、計算に反映する
    return inputs


@app.function
def checked_names(checks, section_button):
    """「求める」にチェックが付いた変数名を、advice.UNKNOWN_ORDER の順に並べて返す（選んでいない断面の寸法は、含めない）"""
    hidden_names = {"w", "h", "w_in", "h_in", "d", "d_in", "w_narrow", "t_f", "t_w"} - set(SECTIONS[section_button][1])    # 選んだ断面に無い寸法（-：集まりから、同じものを除く）
    return [variable_name for variable_name in advice.UNKNOWN_ORDER if checks[variable_name].value and variable_name not in hidden_names]


@app.function
def screen_unit(variable_name):
    """画面に出す単位を返す"""
    if variable_name == "N":
        return translate("[万回]")
    return formulas.unit_text(variable_name)


@app.function
def screen_number(variable_name, table):
    """計算した答えを、画面に出す文字にする（計算できなかったときは「？」）"""
    if table is None:
        return "？"
    number = table.loc[variable_name, "値"]
    if variable_name == "N":
        number = number/COUNT_UNIT                                                      # [回] を、画面の単位に直す
    return formulas.number_text(number)


@app.function
def show_inputs(variable_names, inputs, checks, table):
    """欄を、1行に1つずつ「名前、欄、求めるのチェック」の順に並べる（チェックを付けた値は、欄の代わりに、計算した答えを出す）"""
    cells = []
    for variable_name in variable_names:
        meaning = VARIABLE_INFO[variable_name][1]
        name_text = f"{translate(meaning)} ${formulas.symbol_text(variable_name)}$ {screen_unit(variable_name)}"    # 例：断面の幅 w [mm]（$ で囲んだ記号は、数式と同じ書体になる）
        field, check = inputs[variable_name], ""
        if variable_name in ["S", "S_f"]:                                               # 安全率の欄は、目標を書く所。安全率は、いつも計算して、目標と比べる
            name_text = f"{translate(meaning)} ${variable_name}$ {translate('の目標')}"
            check = translate("以上")
        if variable_name in advice.UNKNOWN_ORDER:
            check = checks[variable_name]
            if check.value:
                field = f'<span class="answer">{screen_number(variable_name, table)}</span>'
        cells.append(f"<div>{marimo.md(name_text).text}</div><div>{field}</div><div>{check}</div>")
    return marimo.Html(f'<div class="inputs">{"".join(cells)}</div>')                    # 並べ方は、app.css の .inputs に書いてある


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
def show_formulas(formula_list, table, targets):
    """計算の式と答えを、枠に入れて並べる（formula_list：formulas.py にある [[求める変数, 式の右辺], …]、table：計算した表。計算できなかったときは None）"""
    lines = []
    for variable_name, right_side in formula_list:
        meaning, explanation = VARIABLE_INFO[variable_name][1], formulas.EXPLANATIONS[variable_name]
        formula = formulas.break_at_equals(formulas.formula_text(variable_name, right_side, table))
        if variable_name in ["S", "S_f"] and table is not None:              # 安全率は、目標と比べる
            formula += translate(formulas.target_text(variable_name, table, targets[variable_name]))
        lines.append(f"**{translate(meaning)}** <small>{translate(explanation)}</small><br>{formula}")
    formulas_html = marimo.md("\n\n".join(lines)).text                       # 1つずつ段落に分けて、数式を画面に出せる形（HTML）に直す
    return marimo.Html(f'<div class="calculation">{formulas_html}</div>')


@app.function
def safety_factor_text(variable_name, table, targets):
    """安全率を1つ、目標に届いているかの印を付けた文字にする（例：S = 2.07 ○（目標 2 以上））"""
    safety_factor, target = table.loc[variable_name, "値"], targets[variable_name]
    mark = "○" if safety_factor >= target else "×"
    shown_number = advice.round_safely(safety_factor, "以下")          # 1.996 が「2」と出て、目標に届いたように見えないように、切り捨てる
    return translate(f"${variable_name}$ = **{shown_number:g}** {mark}（目標 {target:g} 以上）")


@app.cell
def _():
    # 題名と、もう一方の言語の画面へのリンク（英語の画面では、対訳表で「日本語」へのリンクに替わる）
    title, language_link = show_text("# tawami　梁の強度チェック"), show_text("[English](?lang=en)")
    how_to_use = show_text("""
    梁（はり）の曲げ応力、たわみ、安全率、疲労を計算します。分かっている値には、数字を入れてください。知りたい値には、「求める」にチェックを付けてください。

    - **チェックが1つ**：その値と、2つの安全率を計算して、壊れるかどうかを判定します。
    - **チェックが2つ**：安全率が、ちょうど目標になるように、2つの値を求めます（例：断面の高さと、押す力）。

    くわしいことは、次の所に書いてあります。

    - **[解説](https://modelingdesign.github.io/tawami/docs/)**：使い方、計算の考え方、材料の値の出典
    - **設計例**：[板バネ式ボタン](https://modelingdesign.github.io/tawami/docs/examples/button.html)、[棚板](https://modelingdesign.github.io/tawami/docs/examples/shelf.html)（この画面を使って、寸法を決める手順）
    - **[GitHub](https://github.com/modelingdesign/tawami)**：プログラムと、開発元への連絡先
    """)
    # 計算に入っていないこと：見落とさないように、一番上に出す
    caution = show_text("""
    **「壊れません」と出ても、次のことは計算に入っていないので、別に確かめてください。**

    - **大きなたわみ**：たわみが長さの1/10（両端固定梁では、断面の高さの半分）より大きいと、計算と実物の差が大きくなります。
    - **短い梁**：長さが断面の高さの10倍より短いと、計算と実物の差が大きくなります。
    - **弱くなる原因**：角や傷、寸法のばらつき、温度、薬品、力をかけたままにすること。どれも、計算より早く壊れる原因になります。
    - **くり返す回数**：1万回から100万回くらいの範囲を外れると、計算の誤差が大きくなります。

    計算結果は目安です。最後は、試作品で確かめてください。人のけがや事故につながる部品は、この計算だけで決めないでください。
    """)
    # 並べ方は、app.css の .title、.blocks、.caution に書いてある（.text：画面に出せる形の文章から、HTML の文字だけを取り出す）
    marimo.vstack([
        marimo.Html(f'<div class="title">{title.text}{language_link.text}</div>'),
        marimo.Html(f'<div class="blocks"><div>{how_to_use.text}</div><div class="caution">{caution.text}</div></div>'),
    ])
    return


@app.cell
def _():
    # 欄の数字や「求める」が変わったことを、計算のセルに知らせる仕組み：変わるたびに change_count の数が1増えて、それを使っている計算のセルが、もう一度動く
    # 欄を marimo.ui.dictionary で束ねれば、この仕組みは要らない。しかし、計算している間に2つの欄を変えると、先に変えた数字が捨てられて、画面と計算が食い違う（marimo 0.26.1 の不具合）
    change_count, set_change_count = marimo.state(0)

    def tell_change(new_value):
        """欄や「求める」が変わったときに、marimo が呼ぶ（new_value：変わった後の値。ここでは使わない）"""
        set_change_count(lambda count: count + 1)
    return change_count, tell_change


@app.cell
def _(tell_change):
    # 選ぶボタンと、入力欄と、「求める」のチェックを作る（画面に並べるのは、下のセル）
    section_tabs = marimo.ui.tabs({button: "" for button in SECTIONS})                 # 1. 断面の形
    size_inputs = {button: make_inputs(SECTIONS[button][1], tell_change) for button in SECTIONS}    # 断面ごとの、寸法の欄：{ボタン: {変数名: 欄}}
    support_tabs = marimo.ui.tabs({button: "" for button in SUPPORTS})                 # 2. 支え方
    load_inputs = make_inputs(LOADS, tell_change)                                      #    長さ、たわみ、力、回数の欄
    use_choice = marimo.ui.radio(                                                      # 4. 力のかけ方。選ぶと、one_way か two_way が .value に入る
        options={translate("片側だけに力をかける（片振り）"): "one_way", translate("反対側にも、同じだけ力をかける（両振り。往復で1回と数える）"): "two_way"},
        value=translate("片側だけに力をかける（片振り）"),
    )
    material_options = {translate(material_name): MATERIALS[material_name] for material_name in MATERIALS}
    material_choice = marimo.ui.dropdown(options=material_options, value=translate("ABS樹脂"), allow_select_none=False)    # 材料。選ぶと、その材料の値の辞書が .value に入る
    checks = {variable_name: marimo.ui.checkbox(value=(variable_name == "F"), label=translate("求める"), on_change=tell_change) for variable_name in advice.UNKNOWN_ORDER}    # 最初は、押す力だけにチェックを付ける
    return checks, load_inputs, material_choice, section_tabs, size_inputs, support_tabs, use_choice


@app.cell
def _(material_choice, tell_change, use_choice):
    # 材料で決まる値の欄：選んだ材料の代表値を入れておく（材料か、力のかけ方を選び直すと、欄も作り直される）
    material = material_choice.value
    a, b = material[use_choice.value]                                                  # S-N曲線の係数は、力のかけ方でも変わる
    material_inputs = make_inputs({"E": material["E"], "sigma_B": material["sigma_B"], "a": a, "b": b, "S": material["target_S"], "S_f": 1.5}, tell_change)
    return (material_inputs,)


@app.cell
def calculation(change_count, checks, load_inputs, material_inputs, section_tabs, size_inputs, support_tabs, use_choice):
    change_count()                                                                     # 欄の数字や「求める」が変わるたびに、このセルがもう一度動くように、ここで使っておく
    # 欄の値を集めて、計算する。読めない値や、答えの無い組み合わせがあれば、problem に直し方の文を入れて、下のセルに渡す
    section, first_sizes = SECTIONS[section_tabs.value]
    unknown_names = checked_names(checks, section_tabs.value)                          # 知りたい値の変数名（例：["F", "h"]）
    problem, design, targets, table = "", None, None, None
    try:
        if len(unknown_names) not in [1, 2]:
            raise ValueError(f"「求める」のチェックは、1つか2つにしてください（いまは{len(unknown_names)}個です）。")
        numbers = {}                                                                   # {変数名: 数値}
        for _variable_name, _input in {**size_inputs[section_tabs.value], **load_inputs, **material_inputs}.items():    # 「**」：3つの辞書を、1つにまとめる
            if _variable_name not in unknown_names:
                numbers[_variable_name] = read_number(_input.value, VARIABLE_INFO[_variable_name][1])    # .value：欄に打たれた文字
        if "N" in numbers:
            numbers["N"] = COUNT_UNIT*numbers["N"]                                     # 画面の単位を、[回] に直す
        targets = {"S": numbers["S"], "S_f": numbers["S_f"]}
        advice.check_sizes(section, numbers)
        design = {"section": section, "size_names": list(first_sizes), "support": SUPPORTS[support_tabs.value], "fatigue": FATIGUES[use_choice.value], **numbers}    # 辞書の形の説明は、advice.py の最初にある
        design, table = advice.solve_design(design, unknown_names, targets["S"], targets["S_f"])
    except ValueError as error:                                                        # 上の raise や、呼んだ関数が出した、直し方の文
        problem = f"{error}"
    return design, problem, table, targets, unknown_names


@app.cell
def _(checks, load_inputs, material_choice, material_inputs, section_tabs, size_inputs, support_tabs, table, targets, use_choice):
    # 入力欄と、その数字を使う計算を、並べる（並べ方は、app.css の .blocks に書いてある）
    inputs = {**size_inputs[section_tabs.value], **load_inputs, **material_inputs}    # {変数名: 欄}
    _section, _first_sizes = SECTIONS[section_tabs.value]
    _support = SUPPORTS[support_tabs.value]
    support_formulas = formulas.SUPPORT_FORMULAS[_support]
    load_name = "delta" if checks["delta"].value else "F"                              # たわみを求めるときは、たわみの式を、それ以外のときは、力の式を出す
    section_block = marimo.vstack([
        show_text("### 1　断面 <small>から、梁の曲がりにくさを計算する</small>"), section_tabs,
        marimo.Html(f'<div class="drawn-inputs"><div>{pictures.DRAWINGS[_section]}</div><div>{show_inputs(_first_sizes, inputs, checks, table)}</div></div>'),    # 左に寸法の図、右に欄
        show_text(f"<small>{formulas.SECTION_NOTES.get(_section, '')}</small>"),       # get：注意の無い形では、空の文字にする
        show_formulas(formulas.SECTION_FORMULAS[_section], table, targets),
    ])
    support_block = marimo.vstack([
        show_text("### 2　支え方と力 <small>から、梁を曲げようとする力を計算する</small>"), support_tabs,
        show_inputs(["E", "l", "delta", "F"], inputs, checks, table),
        show_text(f"<small>{formulas.SUPPORT_NOTES.get(_support, '')}</small>"),
        show_text("<small>大きくたわむ（大変形）と、計算と実物がずれます。たわみの目安は長さの1/10まで、両端固定梁では断面の高さの半分までです（超えると、応力が計算より大きくなる）。</small>"),
        show_formulas([[load_name, support_formulas[load_name]], ["M", support_formulas["M"]]], table, targets),
    ])
    strength_block = marimo.vstack([
        show_text("### 3　一発破壊 <small>1回だけ力をかけて、壊れないかを計算する</small>"),
        show_inputs(["sigma_B", "S"], inputs, checks, table),
        show_text("<small>目標は、割れないことだけでなく、曲がったまま戻らなくなることも防げる大きさにします。</small>"),
        show_formulas(formulas.STRENGTH_FORMULAS, table, targets),
    ])
    fatigue_block = marimo.vstack([
        show_text("### 4　疲労破壊 <small>くり返し力をかけて、壊れないかを計算する</small>"), use_choice,
        show_inputs(["N", "a", "b", "S_f"], inputs, checks, table),
        show_text("<small>a と b は、くり返しの試験から求めた線（S-N曲線）の、高さと傾きです。材料と、力のかけ方で変わります。</small>"),
        show_formulas(formulas.FATIGUE_FORMULAS[FATIGUES[use_choice.value]], table, targets),
    ])
    marimo.vstack([
        marimo.hstack([show_text("### 材料"), material_choice], justify="start", align="center"),
        show_text(f"<small>選ぶと、弾性率、引張強さ、S-N曲線の係数、安全率の目標に、目安の値が入ります。使う銘柄の値が分かるときは、直してください。{material_choice.value['note']}</small>"),
        marimo.Html(f'<div class="blocks"><div>{section_block}</div><div>{support_block}</div><div>{strength_block}</div><div>{fatigue_block}</div></div>'),
    ])
    return


@app.cell
def judgment(design, problem, table, targets, unknown_names):
    # 判定。入力に間違いがあれば、直し方の文を出して、ここで止める（このセルに名前を付けているのは、画面の下に隠れないように、app.css で位置を決めるため）
    marimo.stop(problem != "", marimo.callout(show_text(f"## 入力を確かめてください\n{problem}"), kind="warn"))
    color, heading, explanation = advice.judge(design, table, targets["S"], targets["S_f"])
    answers = []
    for _variable_name in unknown_names:                                               # 知りたい値の答え
        answers.append(f"{translate(VARIABLE_INFO[_variable_name][1])} ${formulas.symbol_text(_variable_name)}$ = **{screen_number(_variable_name, table)}** {screen_unit(_variable_name)}")
    for _variable_name in ["S", "S_f"]:                                                # 2つの安全率と、目標に届いているかの印
        answers.append(safety_factor_text(_variable_name, table, targets))
    marimo.callout(marimo.md(f"# {translate(heading)}\n{translate(explanation)}<br>{translate('、').join(answers)}"), kind=color)
    return (color,)


@app.cell
def _(color, design, table, targets, unknown_names):
    # 直し方：値を1つだけ変えて、安全率の目標を満たす限界の値を、表にする（計算に時間がかかるので、判定を出した後に求める）
    limits = advice.find_limits(design, table, targets["S"], targets["S_f"])
    solved_name = unknown_names[0]                                     # ほかの値に合わせて決まる値の変数名（例：F）
    if color == "success":                                             # もう目標を満たしているなら、直し方ではなく、余裕を示す
        advice_title = "### 変えてよい範囲（どれか1つを変えるとき）"
    else:
        advice_title = "### 直し方（どれか1つを変える）"
    advice_lines = [f"| 変える所 | 目標を満たす値 | そのときの{VARIABLE_INFO[solved_name][1]} |", "| :-- | :-- | :-- |"]
    for _variable_name, _limit, _direction, _limit_table in limits:    # 表を、1行ずつ書く
        advice_lines.append(f"| {VARIABLE_INFO[_variable_name][1]} | **{screen_number(_variable_name, _limit_table)} {screen_unit(_variable_name)} {_direction}** | {screen_number(solved_name, _limit_table)} {screen_unit(solved_name)} |")
    advice_table = "\n".join(advice_lines)                             # 行と行の間に改行を入れて、1つの文字にまとめる
    marimo.vstack([show_text(f"{advice_title}\n\n{advice_table}"), show_text(formulas.REASONS.get(solved_name, ""))])    # get：理由の文が無いときは、空の文字にする
    return (limits,)


@app.cell
def _():
    # グラフを選ぶボタン：{ボタンの文字: グラフの名前}（ボタンの中身は空にして、選んだグラフは、下のセルで作る）
    graph_buttons = {translate(graph_name): graph_name for graph_name in ["梁の図と、かかる力", "寸法を変えたときの安全率", "修正グッドマン線図", "S-N曲線", "計算した値"]}
    graph_tabs = marimo.ui.tabs({button: "" for button in graph_buttons})
    graph_tabs
    return graph_buttons, graph_tabs


@app.cell
def _(checks, section_tabs):
    # 「寸法を変えたときの安全率」のグラフで、変える所を選ぶボタン（断面の寸法、長さ、たわみ、力。ほかの値に合わせて決まる値は除く）
    dimension_options = {}                                             # {ボタンの文字: 変数名}
    for _variable_name in ["l", *SECTIONS[section_tabs.value][1], "delta", "F"]:    # 「*」：辞書の変数名を、1つずつ並べる
        if _variable_name not in checked_names(checks, section_tabs.value)[:1]:     # [:1]：最初の1つだけを取り出す
            dimension_options[translate(VARIABLE_INFO[_variable_name][1])] = _variable_name
    dimension_choice = marimo.ui.radio(options=dimension_options, value=list(dimension_options)[0], inline=True, label=translate("変える所："))
    return (dimension_choice,)


@app.cell
def _(design, dimension_choice, graph_buttons, graph_tabs, limits, table, targets):
    # 選んだグラフだけを作る
    graph_name = graph_buttons[graph_tabs.value]
    if graph_name == "梁の図と、かかる力":
        graph = plots.plot_beam_forces(table, design["support"])
    elif graph_name == "寸法を変えたときの安全率":
        dimension_tables = advice.calculate_dimension_range(design, dimension_choice.value, limits)
        graph = plots.plot_safety_factors(dimension_tables, dimension_choice.value, targets["S"], targets["S_f"])
        graph = plots.mark_current_dimension(graph, table.loc[dimension_choice.value, "値"])
    elif graph_name == "修正グッドマン線図":
        graph = plots.plot_goodman(table)
    elif graph_name == "S-N曲線":
        graph = plots.plot_sn_curve(table)
    else:
        graph = None                                                   # 「計算した値」には、グラフが無い

    # 画面に出す
    if graph is None:
        graph_parts = [show_text(table.to_html())]                     # 結果の表
    else:                                                              # 題名は、狭い画面でも切れないように、グラフから出して、文章として書く
        if IN_ENGLISH:
            graph = english.graph_to_english(graph)
        graph_parts = [marimo.md(f"**{graph.layout.title.text}**<br>{graph.layout.title.subtitle.text}"), graph]
        graph.update_layout(title_text="", title_subtitle_text="", margin_t=30, font_size=14, dragmode=False)    # dragmode=False：指でなぞったときに、拡大せずに画面を送る
    if graph_name == "寸法を変えたときの安全率":
        graph_parts = [dimension_choice, *graph_parts]                 # グラフの上に、変える所を選ぶボタンを置く
    marimo.vstack(graph_parts)
    return


if __name__ == "__main__":
    app.run()
