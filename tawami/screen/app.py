"""操作画面（分かっている値に数字を入れ、知りたい値に「求める」のチェックを付けると、計算の式と答え、壊れるかどうか、直し方が出る）

リポジトリの一番上のフォルダで「python -m tawami」を実行すると、ブラウザで開く。
ここには、画面の並べ方だけを書く。計算、判定、直し方、グラフは、どれも tawami のすぐ下のファイルにある（advice.py、trouble.py、plots.py など）。
画面だけで使う、数式は formulas.py、絵は pictures.py、見た目の細かい指定は app.css にある。

アドレスの後ろに「?lang=en」と付けて開くと、英語の画面になる。画面に出す文は、どれも日本語で書き、translate か show_text に渡す。
英語の画面では、渡した文が、english.py の対訳表で英語に替わる（文を足したり直したりしたら、対訳表にも書く。書き忘れは、tests/test_english.py が見つける）。

marimo では、画面を @app.cell の付いた関数（セル）に分けて書く。セルの最後に書いた値が、画面に出る。
欄の値が変わると、それを使っているセルだけが、自動でもう一度動く。
セルの引数は、ほかのセルから受け取る変数を、return は、ほかのセルに渡す変数を表す。「_」で始まる変数は、そのセルの中だけで使う。
"""
import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="full",
    app_title="tawami｜梁の強度計算（曲げ応力、たわみ、安全率、疲労）1DCAE、Python",
    css_file="app.css",
)

with app.setup:    # ここで読み込んだものと、ここで決めた値は、下のどの関数でも使える
    import unicodedata                               # 全角の数字を、半角に直すために使う
    import marimo                                    # 画面を作るライブラリ
    import tawami                                    # 断面、支え方、応力、疲労の関数
    from tawami import advice, plots, solver, texts, trouble    # 判定と直し方、グラフ、断面の形の確認、数値を文字にする関数、計算できない理由
    from tawami.materials import MATERIALS           # 材料の代表値
    from tawami.screen import english, formulas, pictures    # 英語の対訳表、数式、絵
    from tawami.variables import VARIABLE_INFO, unknown1, unknown2, unknown3, unknown4    # 変数の単位と意味、知りたい値に書く変数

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
        pictures.FIXED_FREE + translate("片持ち梁<small>先端に力</small>"): tawami.fixed_free,
        pictures.SUPPORTED_SUPPORTED + translate("両端単純支持梁<small>中央に力</small>"): tawami.supported_supported,
        pictures.FIXED_FIXED + translate("両端固定梁<small>中央に力</small>"): tawami.fixed_fixed,
        pictures.FIXED_FREE_DISTRIBUTED + translate("片持ち梁<small>全体に力</small>"): tawami.fixed_free_distributed,
        pictures.SUPPORTED_SUPPORTED_DISTRIBUTED + translate("両端単純支持梁<small>全体に力</small>"): tawami.supported_supported_distributed,
        pictures.FIXED_FIXED_DISTRIBUTED + translate("両端固定梁<small>全体に力</small>"): tawami.fixed_fixed_distributed,
    }
    # 回数は、けたが多くて打ち間違えやすいので、画面では [万回] で書く（英語では、[million cycles]：100万回）
    COUNT_UNIT = 1000000 if IN_ENGLISH else 10000
    # 長さ、たわみ、力、回数の欄に、最初に入れておく値（回数は、100万回）
    LOADS = {"l": 10, "delta": 0.7, "F": 1, "N": 1000000//COUNT_UNIT}
    # 力のかけ方：{materials.py で使う名前: 疲労の関数}
    FATIGUES = {"one_way": tawami.fatigue_one_way, "two_way": tawami.fatigue_two_way}
    # 2つの安全率（一発破壊と、疲労破壊）と、「求める」を選べる値
    # 弾性率や引張強さは、材料で決まっていて変えにくいので、選べないようにする
    # 横の板の厚み t_f は、T字形などで答えが見つからないことがあるので、選べないようにする（厚みを変えても、曲がりにくさがほとんど変わらない所があるため）
    FACTOR_NAMES = ["S", "S_f"]
    UNKNOWN_ORDER = [*advice.ADJUSTED_ORDER, *FACTOR_NAMES]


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
    """「求める」にチェックが付いた変数名を、UNKNOWN_ORDER の順に並べて返す（選んでいない断面の寸法は、含めない）"""
    hidden_names = {"w", "h", "w_in", "h_in", "d", "d_in", "w_narrow", "t_f", "t_w"} - set(SECTIONS[section_button][1])    # 選んだ断面に無い寸法（-：集まりから、同じものを除く）
    return [variable_name for variable_name in UNKNOWN_ORDER if checks[variable_name].value and variable_name not in hidden_names]


@app.function
def without_factors(unknown_names):
    """「求める」を付けた変数名のリストから、安全率を除いて返す（例：["F", "h", "S", "S_f"] → ["F", "h"]）"""
    return [variable_name for variable_name in unknown_names if variable_name not in FACTOR_NAMES]


@app.function
def screen_unit(variable_name):
    """画面に出す単位を返す"""
    if variable_name == "N":
        return translate("[万回]")
    return texts.unit_text(variable_name)


@app.function
def screen_number(variable_name, table):
    """計算した答えを、画面に出す文字にする（計算できなかったときは「？」）"""
    if table is None:
        return "？"
    number = table.loc[variable_name, "値"]
    if variable_name in FACTOR_NAMES:
        return texts.factor_text(number)
    if variable_name == "N":
        number = number/COUNT_UNIT                         # [回] を、画面の単位に直す
    return texts.number_text(number)


@app.function
def show_field(field_name, field, unit, check=""):
    """欄を1つ、上から「名前、欄と単位、求めるのチェック」の順に並べた HTML にする（並べ方は、app.css の .field に書いてある）"""
    return f'<div class="field"><div>{marimo.md(field_name).text}</div><div>{field} {unit}</div><div>{check}</div></div>'


@app.function
def show_fields(variable_names, inputs, checks, table):
    """欄を、横に並べる（「求める」のチェックを付けた値は、欄の代わりに、計算した答えを出す）"""
    fields = []
    for variable_name in variable_names:
        meaning = "安全率" if variable_name in FACTOR_NAMES else VARIABLE_INFO[variable_name][1]    # 安全率は、まとまりの見出しで、どちらの安全率か分かるので、短く書く
        field_name = f"{translate(meaning)} ${formulas.symbol_text(variable_name)}$"                      # 例：断面の幅 w（$ で囲んだ記号は、数式と同じ書体になる）
        field, check = inputs[variable_name], checks.get(variable_name, "")                # get：「求める」の無い変数（材料の値など）では、空の文字にする
        if check != "" and check.value:
            field = f'<span class="answer">{screen_number(variable_name, table)}</span>'
        fields.append(show_field(field_name, field, screen_unit(variable_name), check))
    return f'<div class="fields">{"".join(fields)}</div>'


@app.function
def show_change(power):
    """値を1割増やしたときの、安全率の変わり方を、色の付いた文字にする（power：安全率が、その値の何乗に比例するか。緑：強くなる、赤：弱くなる）"""
    change_text = texts.change_text(power)
    if change_text.startswith("+"):
        return f'<span class="stronger">▲ {change_text}</span>'
    if change_text.startswith("-"):
        return f'<span class="weaker">▼ {change_text}</span>'
    return change_text


@app.function
def read_number(text, meaning):
    """欄に打たれた文字を、数値に直す（読めなければ、直し方を書いて止める。meaning：直し方の文に出す、欄の名前）"""
    try:
        number = float(unicodedata.normalize("NFKC", text))    # 全角の「０．７」も読めるように、半角の「0.7」に直してから、数値にする
    except ValueError:
        raise ValueError(f"「{meaning}」には、数字だけを書いてください（例：0.7）。") from None
    if not number > 0:
        raise ValueError(f"「{meaning}」には、0 より大きい数字を書いてください。")
    if not 1e-6 < number < 1e9:                                # 計算できる桁数を超えないように、けたの打ち間違いを止める
        raise ValueError(f"「{meaning}」の数字が、{'小さすぎます' if number < 1 else '大きすぎます'}。けたを見直してください。")
    return number


@app.function
def check_unknown_count(unknown_names):
    """「求める」の数が合わなければ、直し方を書いて止める（unknown_names：「求める」を付けた変数名のリスト）"""
    other_names = without_factors(unknown_names)                       # 安全率のほかに、「求める」を付けた値
    names_text = "、".join(f"「{VARIABLE_INFO[variable_name][1]}」" for variable_name in other_names)
    typed_count = 2 - (len(unknown_names) - len(other_names))          # 数字を入れた安全率の数（0 から 2）
    if typed_count == 0 and len(other_names) == 0:
        raise ValueError("「求める」が、安全率のほかに、1つも付いていません。知りたい値に付けてください。ふつうは「押す力」か「押した所のたわみ」に付けます（片方を決めると、もう片方が決まるため）。")
    if typed_count == 0 and len(other_names) > 2:
        raise ValueError(f"「求める」は、安全率のほかに、2つまでです。いま、{names_text}に付いています。どれかを外してください。")
    if typed_count > 0 and len(other_names) < typed_count + 1:         # 安全率に数字を入れると、その分だけ、ほかの値を求められるようになる
        raise ValueError(f"安全率に数字を入れたときは、その安全率になる寸法や回数を求めます。断面の高さや梁の長さなど、知りたい値に、あと{typed_count + 1 - len(other_names)}つ、「求める」を付けてください。")
    if typed_count > 0 and len(other_names) > typed_count + 1:
        raise ValueError(f"「求める」が多すぎます。いま、安全率のほかに、{names_text}に付いています。どれかを外してください。")


@app.function
def show_formulas(title, formula_list, table, unknown_names, targets):
    """計算の式と答えを、見出しを付けて、枠に入れて並べる（formula_list：formulas.py にある [[求める変数, 式の右辺], …]、table：計算した表。計算できなかったときは None）"""
    lines = []
    for variable_name, right_side in formula_list:
        meaning = formulas.FORMULA_NAMES.get(variable_name, VARIABLE_INFO[variable_name][1])    # get：名前の付いていない式では、変数の意味を使う
        explanation = formulas.EXPLANATIONS[variable_name]
        formula = formulas.break_at_equals(formulas.formula_text(variable_name, right_side, table, unknown_names))
        if variable_name in FACTOR_NAMES and table is not None:              # 安全率は、目標と比べる
            formula += translate(formulas.target_text(variable_name, table, targets[variable_name]))
        lines.append(f"**{translate(meaning)}** <small>{translate(explanation)}</small><br>{formula}")
    formulas_html = marimo.md("\n\n".join(lines)).text                       # 1つずつ段落に分けて、数式を画面に出せる形（HTML）に直す
    return f'<div>{show_text(title).text}<div class="calculation">{formulas_html}</div></div>'


@app.function
def show_card(title, choice, fields, picture="", note=""):
    """入力のまとまりを1つ、枠に入れて並べる（title：見出し、choice：選ぶ欄、fields：数字の欄、picture：選んだ形の図、note：注意）"""
    note_html = show_text(f"<small>{note}</small>").text if note else ""
    return f'<div class="card"><div class="card-title">{show_text(title).text}{choice}</div><div class="card-body">{picture}<div>{fields}{note_html}</div></div></div>'


@app.function
def show_gauge(variable_name, table, targets):
    """安全率を、色の付いた棒の上の印で示す（赤：1 未満で、壊れる。黄：目標に届かない。緑：目標以上）"""
    safety_factor, target = table.loc[variable_name, "値"], targets[variable_name]
    if safety_factor < 1:
        color = "danger"
    elif safety_factor < target:
        color = "warning"
    else:
        color = "success"
    one_position = min(50/target, 50)                                        # 1 の所の、棒の左端からの位置 [%]（目標は、いつも真ん中の 50 [%] に来る）
    now_position = min(50*safety_factor/target, 100)                         # 今の安全率の位置 [%]（目標の2倍を超えたら、右の端で止める）
    factor_name = show_text(f"{VARIABLE_INFO[variable_name][1]} ${variable_name}$").text
    return f'''<div class="gauge {color}" style="--one: {one_position}%; --now: {now_position}%">
        <div class="gauge-text">{factor_name}<b>{screen_number(variable_name, table)}</b></div><div class="gauge-bar"><i></i></div>
        <div class="gauge-marks"><span>1</span><span>{translate(f"目標 {target:g}")}</span></div></div>'''


@app.cell
def header():
    # 題名と、解説や開発元へのリンク
    title = show_text("# tawami　梁の強度チェック")
    links = show_text("[使い方](https://modelingdesign.github.io/tawami/docs/screen_guide.html) [解説](https://modelingdesign.github.io/tawami/docs/) [設計例：ボタン](https://modelingdesign.github.io/tawami/docs/examples/button.html) [設計例：棚板](https://modelingdesign.github.io/tawami/docs/examples/shelf.html) [GitHub](https://github.com/modelingdesign/tawami)")
    language_link = show_text("[English](?lang=en)")                   # もう一方の言語の画面へのリンク（英語の画面では、対訳表で「日本語」へのリンクに替わる）
    how_to_use = show_text("材料と形を選び、分かっている数字を入れます。知りたい値には「求める」を付けます。**寸法に付けると、安全率の目標を満たす寸法**が出ます。最初に入っているのは、練習用の数字です。")
    # 計算に入っていないこと：見落とさないように、一番上に1行で出し、押すと全部が開くようにする
    caution_title = translate("**「壊れません」と出ても、大きなたわみ、短い梁、角や傷、温度や薬品などは、計算に入っていません。最後は、試作品で確かめてください。**")
    caution = show_text("""
    - **大きなたわみ**：たわみが長さの1/10（両端固定梁では、断面の高さの半分）より大きいと、計算と実物の差が大きくなります。
    - **短い梁**：長さが断面の高さの10倍より短いと、計算と実物の差が大きくなります。
    - **弱くなる原因**：角や傷、寸法のばらつき、温度、薬品、力をかけたままにすること。どれも、計算より早く壊れる原因になります。
    - **くり返す回数**：1万回から100万回くらいの範囲を外れると、計算の誤差が大きくなります。

    計算結果は目安です。人のけがや事故につながる部品は、この計算だけで決めないでください。
    """)
    marimo.Html(f'''<div class="title">{title.text}<div class="links">{links.text}{language_link.text}</div></div><div class="how-to-use">{how_to_use.text}</div>
        <details class="caution"><summary>{marimo.md(caution_title).text} <u>{translate("くわしく")}</u></summary>{caution.text}</details>''')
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
    # 選ぶ欄と、数字の欄と、「求める」のチェックを作る（画面に並べるのは、下のセル）
    material_options = {translate(material_name): MATERIALS[material_name] for material_name in MATERIALS}
    material_choice = marimo.ui.dropdown(options=material_options, value=translate("ABS樹脂"), allow_select_none=False)    # 材料。選ぶと、その材料の値の辞書が .value に入る
    section_tabs = marimo.ui.tabs({button: "" for button in SECTIONS})                 # 1. 断面の形を選ぶ絵のボタン（ボタンの中身は空にする。選んだボタンが .value に入る）
    size_inputs = {section: make_inputs(first_sizes, tell_change) for section, first_sizes in SECTIONS.values()}    # 断面ごとの、寸法の欄：{断面の関数: {変数名: 欄}}
    support_tabs = marimo.ui.tabs({button: "" for button in SUPPORTS})                 # 2. 支え方を選ぶ絵のボタン
    load_inputs = make_inputs(LOADS, tell_change)                                      #    長さ、たわみ、力、回数の欄
    use_choice = marimo.ui.radio(                                                      # 4. 力のかけ方。選ぶと、one_way か two_way が .value に入る
        options={translate("押して離す（片振り）"): "one_way", translate("反対側にも押す（両振り）"): "two_way"}, value=translate("押して離す（片振り）"), inline=True,
    )
    checks = {variable_name: marimo.ui.checkbox(value=(variable_name in ["F", "S", "S_f"]), label=translate("求める"), on_change=tell_change) for variable_name in UNKNOWN_ORDER}    # 最初は、押す力と、2つの安全率に付けておく
    return checks, load_inputs, material_choice, section_tabs, size_inputs, support_tabs, use_choice


@app.cell
def _(material_choice, tell_change, use_choice):
    # 材料で決まる値の欄：選んだ材料の代表値を入れておく（材料か、力のかけ方を選び直すと、欄も作り直される）
    material = material_choice.value
    a, b = material[use_choice.value]                                                  # S-N曲線の係数は、力のかけ方でも変わる
    material_inputs = make_inputs({"E": material["E"], "sigma_B": material["sigma_B"], "a": a, "b": b}, tell_change)
    first_targets = {"S": material["target_S"], "S_f": 1.5}                            # 安全率の目標（一発破壊の目標は、材料で変わる）
    factor_inputs = make_inputs(first_targets, tell_change)                            # 安全率を、数字で決めるときに使う欄（最初は、目標と同じ数字を入れておく）
    target_inputs = make_inputs(first_targets, tell_change)                            # 判定に使う、安全率の目標の欄
    return factor_inputs, material_inputs, target_inputs


@app.cell
def calculation(change_count, checks, factor_inputs, load_inputs, material_inputs, section_tabs, size_inputs, support_tabs, target_inputs, use_choice):
    change_count()                                                                     # 欄の数字や「求める」が変わるたびに、このセルがもう一度動くように、ここで使っておく
    # 欄の値を集めて、計算する。読めない値があれば、problem に直し方の文を入れる。答えの無い組み合わせなら、stuck_parts に並べた関数を入れる（どちらも、下のセルで画面に出す）
    section, first_sizes = SECTIONS[section_tabs.value]
    unknown_names = checked_names(checks, section_tabs.value)                          # 知りたい値の変数名（例：["F", "h", "S", "S_f"]）
    problem, stuck_parts, parts, targets, table, usual_values = "", None, None, None, None, None
    try:
        check_unknown_count(unknown_names)
        targets = {_factor_name: read_number(target_inputs[_factor_name].value, "安全率の目標") for _factor_name in FACTOR_NAMES}    # .value：欄に打たれた文字
        usual_values = {**first_sizes, **LOADS, **targets}                             # {変数名: 数値}。「求める」を付けた値には、最初の値を入れておく（計算できないときに、理由を調べるために使う）
        for _variable_name, _input in {**size_inputs[section], **load_inputs, **material_inputs, **factor_inputs}.items():    # 「**」：4つの辞書を、1つにまとめる
            if _variable_name not in unknown_names:
                usual_values[_variable_name] = read_number(_input.value, VARIABLE_INFO[_variable_name][1])
        usual_values["N"] = COUNT_UNIT*usual_values["N"]                               # 画面の単位を、[回] に直す
        values = {**usual_values, **dict(zip(unknown_names, [unknown1, unknown2, unknown3, unknown4]))}    # 「求める」を付けた値を、unknown1 などに替える（zip：2つのリストから、1つずつ取り出して組にする）
        parts = [                                                                      # example.py と同じように、4つの関数を並べる
            section(**{_size_name: values[_size_name] for _size_name in first_sizes}),    # 例：rectangle(w=3.4, h=0.9)
            SUPPORTS[support_tabs.value](E=values["E"], l=values["l"], delta=values["delta"], F=values["F"]),
            tawami.bending_stress(sigma_B=values["sigma_B"], S=values["S"]),
            FATIGUES[use_choice.value](a=values["a"], b=values["b"], N=values["N"], S_f=values["S_f"]),
        ]
        solver.check_sizes([section], solver.typed_values(parts))                      # 欄に入れた寸法が、断面の形になるか
        stuck_parts = parts
        table = advice.calculate_for_targets(parts, targets)
        stuck_parts = None                                                             # 計算できたので、空に戻す
    except ValueError as error:                                                        # 上の関数が出した、直し方の文
        problem = f"{error}"
    return parts, problem, stuck_parts, table, targets, unknown_names, usual_values


@app.cell
def input_cards(checks, factor_inputs, load_inputs, material_choice, material_inputs, section_tabs, size_inputs, support_tabs, table, target_inputs, use_choice):
    # 入力欄を、材料と、プログラムの4つの関数と同じ4つのまとまりに分けて、並べる（並べ方は、app.css の .cards に書いてある）
    _section, _first_sizes = SECTIONS[section_tabs.value]
    _support = SUPPORTS[support_tabs.value]
    inputs = {**size_inputs[_section], **load_inputs, **material_inputs, **factor_inputs}    # {変数名: 欄}
    target_fields = {_factor_name: show_field(translate("安全率の目標"), target_inputs[_factor_name], translate("以上")) for _factor_name in FACTOR_NAMES}
    count_notes = {"one_way": "", "two_way": "回数は、往復で1回と数えます。"}         # {力のかけ方: 回数の数え方の注意}
    cards = [
        show_card("### 材料", material_choice, show_fields(["E", "sigma_B", "a", "b"], inputs, checks, table), note=f"目安の値です。使う銘柄の値が分かるときは、直してください。{material_choice.value['note']}"),
        show_card("### 1　断面", section_tabs, show_fields(_first_sizes, inputs, checks, table), pictures.DRAWINGS[_section], formulas.SECTION_NOTES.get(_section, "")),    # get：注意の無い形では、空の文字にする
        show_card("### 2　支え方と力", support_tabs, show_fields(["l", "delta", "F"], inputs, checks, table), note=formulas.SUPPORT_NOTES.get(_support, "")),
        show_card("### 3　一発破壊", "", f'<div class="fields">{show_fields(["S"], inputs, checks, table)}{target_fields["S"]}</div>'),
        show_card("### 4　疲労破壊", use_choice, f'<div class="fields">{show_fields(["N", "S_f"], inputs, checks, table)}{target_fields["S_f"]}</div>', note=count_notes[use_choice.value]),
    ]
    marimo.Html(f'<div class="cards">{"".join(cards)}</div>')
    return


@app.cell
def judgment(problem, stuck_parts, table, targets):
    # 判定。計算できなければ、そのことを出して、ここで止める（セルの名前は、app.css で、画面の中の位置を決めるために付けている）
    marimo.stop(stuck_parts is not None, marimo.callout(show_text("# △ 計算できません\n理由と、計算できる組み合わせを調べて、下に出します（数秒かかることがあります）。"), kind="warn"))
    marimo.stop(problem != "", marimo.callout(show_text(f"# △ 入力を直してください\n{problem}"), kind="warn"))
    heading, explanation = advice.judge_beam(table, targets)
    color = {"×": "danger", "△": "warn", "○": "success"}[heading[0]]   # 見出しの最初の印で、枠の色を決める（danger：赤、warn：黄、success：緑）
    marimo.callout(marimo.md(f"# {translate(heading)}\n{translate(explanation)}"), kind=color)
    return (color,)


@app.cell
def no_answer(stuck_parts, targets, unknown_names, usual_values):
    # 計算できないとき：理由と、「求める」を1つ付け替えれば計算できる組み合わせを出す
    marimo.stop(stuck_parts is None)
    reason = trouble.explain_trouble(stuck_parts, targets, usual_values)
    alternatives = trouble.find_alternatives(stuck_parts, targets, usual_values)
    alternative_lines = ["### こうすると、計算できます", "", "| 「求める」の付け替え | 答え |", "| :-- | :-- |"]
    for _removed_name, _added_name, _table in alternatives:            # 表を、1行ずつ書く
        _answer_texts = []                                             # 付け替えた後に「求める」が付いている値の、答え
        for _variable_name in [_added_name, *without_factors(unknown_names)]:
            if _variable_name != _removed_name:
                _answer_texts.append(translate(f"{VARIABLE_INFO[_variable_name][1]} {texts.value_text(_variable_name, _table.loc[_variable_name, '値'])}"))
        alternative_lines.append(f"| {VARIABLE_INFO[_removed_name][1]} → {VARIABLE_INFO[_added_name][1]} | {translate('、').join(_answer_texts)} |")
    if alternatives == []:                                             # 1つ付け替えるだけでは、計算できないとき
        alternative_lines = ["「求める」を1つ付け替えるだけでは、計算できません。安全率に「求める」を付けて、ほかの「求める」を減らしてみてください。"]
    marimo.vstack([show_text(f"**理由**：{reason}"), show_text("\n".join(alternative_lines))])
    return


@app.cell
def answers(parts, problem, table, targets, unknown_names):
    # 安全率の棒と、求めた値と、注意
    marimo.stop(problem != "")
    answer_texts = []
    for _variable_name in without_factors(unknown_names):              # 安全率は、棒の横に出すので、ここでは除く
        answer_texts.append(f"{translate(VARIABLE_INFO[_variable_name][1])} ${formulas.symbol_text(_variable_name)}$ = **{screen_number(_variable_name, table)}** {screen_unit(_variable_name)}")
    answer_parts = [marimo.Html(show_gauge("S", table, targets) + show_gauge("S_f", table, targets)), marimo.md(translate("求めた値：") + translate("、").join(answer_texts))]
    cautions = advice.find_cautions(parts, table)
    if cautions != []:
        caution_lines = ["**⚠ 計算と実物の差が、大きくなります**", ""]
        for _caution in cautions:
            caution_lines.append(f"- {_caution}")
        answer_parts.append(show_text("\n".join(caution_lines)))
    marimo.vstack(answer_parts, gap=0.25)
    return


@app.cell
def fixes(color, parts, table, targets):
    # 直し方：値を1つだけ変えたときに、強くなるか弱くなるかと、安全率の目標を満たす限界の値を、表にする（計算に時間がかかるので、判定を出した後に求める）
    powers = advice.find_powers(parts, table)                          # 安全率が、それぞれの値の何乗に比例するか
    limits = advice.find_limits(parts, table, powers, targets)
    adjusted_name = advice.find_adjusted_name(parts)                   # ほかの値に合わせて、一緒に変わる値（例：F）
    if color == "success":                                             # もう目標を満たしているなら、直し方ではなく、余裕を示す
        advice_lines = ["### 変えてよい範囲（どれか1つを変えるとき）", ""]
    else:
        advice_lines = ["### 直し方（どれか1つを変える）", ""]
    advice_lines += [f"| 変える所 | 1割増やすと<br>安全率は | 目標を満たす値 | そのときの ${formulas.symbol_text(adjusted_name)}$ |", "| :-- | :-- | :-- | :-- |"]
    for _variable_name, _power in powers.items():                      # 表を、1行ずつ書く
        _limit_cells = "- | -"                                         # その値だけを変えても、目標を満たせないとき
        if _variable_name in limits:
            _limit, _direction, _limit_table = limits[_variable_name]
            _limit_cells = f"**{texts.value_text(_variable_name, _limit)} {_direction}** | {texts.value_text(adjusted_name, _limit_table.loc[adjusted_name, '値'])}"
        _meaning = "たわみ" if _variable_name == "delta" else VARIABLE_INFO[_variable_name][1]    # 「押した所のたわみ」は長いので、短く書く
        if _variable_name != "E":                                      # 弾性率は、材料で決まっていて、それだけを変えることはできないので、表には出さない
            advice_lines.append(f"| {_meaning} ${formulas.symbol_text(_variable_name)}$ | {show_change(_power)} | {_limit_cells} |")
    if limits == {}:
        advice_lines.append("\n1つだけを変えても、目標は満たせません。2つ以上を変えるか、材料を替えてください。")
    advice_table = show_text("\n".join(advice_lines))                  # 行と行の間に改行を入れて、1つの文字にまとめる

    # 理由：どういう梁ほど壊れにくいかと、安全率が何に比例するか（並べ方は、app.css の .reason に書いてある）
    reason_html = f"<b>{translate(advice.explain_direction(parts))}</b>"
    proportion = advice.find_proportion(parts, powers)
    if proportion is not None:                                         # 簡単な式になるとき
        reason_html += f"<div>{marimo.md(formulas.proportion_text(proportion)).text}{show_text(formulas.explain_proportion(proportion)).text}</div>"
    marimo.vstack([advice_table, marimo.Html(f'<div class="reason">{reason_html}</div>')], gap=0.25)
    return (limits,)


@app.cell
def equations(section_tabs, support_tabs, table, targets, unknown_names, use_choice):
    # 計算の式。計算できないときも、記号の式だけを出す
    section_formulas = formulas.SECTION_FORMULAS[SECTIONS[section_tabs.value][0]]
    support_formulas = formulas.SUPPORT_FORMULAS[SUPPORTS[support_tabs.value]]
    load_name = "delta" if unknown_names[:1] == ["delta"] else "F"     # たわみを求めるときは、たわみの式を、それ以外のときは、力の式を出す（[:1]：最初の1つだけを取り出す）
    load_formulas = [[load_name, support_formulas[load_name]], ["M", support_formulas["M"]]]
    fatigue_formulas = formulas.FATIGUE_FORMULAS[FATIGUES[use_choice.value]]
    equation_names = [_variable_name for _variable_name, _right_side in [*section_formulas, *load_formulas, *formulas.STRENGTH_FORMULAS, *fatigue_formulas]]    # 全部の式の、求める変数
    marimo.vstack([
        show_text(f"## 計算の式\n{formulas.explain_equations(equation_names, unknown_names)}"),
        marimo.Html(f'''<div class="formula-blocks">
            {show_formulas("### 1　断面", section_formulas, table, unknown_names, targets)}
            {show_formulas("### 2　支え方と力", load_formulas, table, unknown_names, targets)}
            {show_formulas("### 3　一発破壊", formulas.STRENGTH_FORMULAS, table, unknown_names, targets)}
            {show_formulas("### 4　疲労破壊", fatigue_formulas, table, unknown_names, targets)}</div>'''),
    ])
    return


@app.cell
def graph_choice():
    # グラフを選ぶボタン（ボタンの中身は空にして、選んだグラフは、下のセルで作る）
    graph_guides = {                                                   # {グラフの名前: 見方の説明}
        "力のかかり方": "梁のどこに、大きな力がかかるかを見ます。**橙の点の所が、一番強く曲げられる所**です。",
        "寸法を変えると": "寸法を1つだけ変えると、安全率がどう変わるかを見ます。**灰色の縦の線が、今の寸法**です。",
        "くり返しに耐えるか": "**橙の丸（この梁）が、薄い青の範囲の中**にあれば、決めた回数までくり返しても、壊れません。",
        "何回で壊れるか": "青い線は、その回数で壊れる境目です。**橙の丸（この梁）が、青い線より下**にあれば、決めた回数までくり返しても、壊れません。",
        "計算した値": "計算の途中の値も含めた、全部の値です。",
    }
    graph_buttons = {translate(graph_name): graph_name for graph_name in graph_guides}    # {ボタンの文字: グラフの名前}
    graph_tabs = marimo.ui.tabs({button: "" for button in graph_buttons})
    marimo.hstack([show_text("## グラフ"), graph_tabs], justify="start", align="center", wrap=True)
    return graph_buttons, graph_guides, graph_tabs


@app.cell
def _(section_tabs):
    # 「寸法を変えると」のグラフで、変える所を選ぶボタン（長さ、断面の寸法、たわみ、力）
    dimension_options = {}                                             # {ボタンの文字: 変数名}
    for _variable_name in ["l", *SECTIONS[section_tabs.value][1], "delta", "F"]:    # 「*」：辞書の変数名を、1つずつ並べる
        dimension_options[translate(VARIABLE_INFO[_variable_name][1])] = _variable_name
    dimension_choice = marimo.ui.radio(options=dimension_options, value=list(dimension_options)[0], inline=True, label=translate("変える所："))
    return (dimension_choice,)


@app.cell
def graph(dimension_choice, graph_buttons, graph_guides, graph_tabs, limits, parts, support_tabs, table, targets):
    # 選んだグラフだけを描く
    graph_name, changed_name = graph_buttons[graph_tabs.value], dimension_choice.value
    marimo.stop(                                                       # 変える所に、ほかの値に合わせて決まる値（例：F）を選んだとき
        graph_name == "寸法を変えると" and changed_name == advice.find_adjusted_name(parts),
        marimo.vstack([dimension_choice, show_text(f"「{VARIABLE_INFO[changed_name][1]}」は、ほかの欄の数字に合わせて決まるので、変えられません。ほかの所を選んでください。")]),
    )
    if graph_name == "力のかかり方":
        chosen_graph = plots.plot_beam_forces(table, SUPPORTS[support_tabs.value])
    elif graph_name == "寸法を変えると":
        dimension_tables = advice.calculate_range(parts, table, changed_name, limits)
        chosen_graph = plots.plot_safety_factors(dimension_tables, changed_name, targets["S"], targets["S_f"])
        chosen_graph = plots.mark_current_dimension(chosen_graph, table.loc[changed_name, "値"])
    elif graph_name == "くり返しに耐えるか":
        chosen_graph = plots.plot_goodman(table)
    elif graph_name == "何回で壊れるか":
        chosen_graph = plots.plot_sn_curve(table)

    # 画面に出す
    if graph_name == "計算した値":
        graph_parts = [show_text(table.to_html())]                     # 結果の表
    else:                                                              # 題名は、狭い画面でも切れないように、グラフから出して、文章として書く
        if IN_ENGLISH:
            chosen_graph = english.graph_to_english(chosen_graph)
        graph_parts = [marimo.md(f"**{chosen_graph.layout.title.text}**<br>{chosen_graph.layout.title.subtitle.text}"), chosen_graph]
        chosen_graph.update_layout(title_text="", title_subtitle_text="", margin_t=30, font_size=14, dragmode=False)    # dragmode=False：指でなぞったときに、拡大せずに画面を送る
    if graph_name == "寸法を変えると":
        graph_parts = [show_text(advice.explain_direction(parts)), dimension_choice, *graph_parts]    # グラフの上に、上がるか下がるかの理由と、変える所を選ぶボタンを置く
    marimo.vstack([show_text(graph_guides[graph_name]), *graph_parts])
    return


if __name__ == "__main__":
    app.run()
