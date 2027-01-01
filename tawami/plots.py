"""グラフを作る

どの関数も、計算の結果の表を渡すと、グラフを返す（画面には出さない）。
ブラウザで見るときは、plot_goodman(result).show() のように、後ろに .show() を付ける。操作画面には、返ってきたグラフをそのまま置ける。
"""
import math                                       # 対数の計算に使う
import plotly.graph_objects                       # グラフを描くライブラリ。使うときは、plotly.graph_objects.Figure のように書く
import plotly.subplots                            # 1枚の中に、いくつかのグラフを並べるために使う
from tawami.fatigue import breaking_amplitude     # S-N曲線の線を引くための計算
from tawami.supports import forces_along_beam     # 梁の位置ごとの力の計算
from tawami.supports import fixed_free, supported_supported                                              # 支え方の関数（1か所を押す）
from tawami.supports import fixed_free_distributed, supported_supported_distributed, fixed_fixed_distributed    # 支え方の関数（全体に力をかける）

# グラフの色（解説の図と同じ色にしている）
BLUE = "#1f5fa8"
LIGHT_BLUE = "#e8eef6"
ORANGE = "#c4510a"
GRAY = "#6b6b6b"
LIGHT_GRAY = "#d9d9d9"


def count_text(count):
    """回数を、読みやすい文字にする（例：1000000 → 100万回）"""
    if count >= 1e8:
        return f"{round(count/1e8, 1):,g}億回"      # 「,」：3桁ごとに区切る。「g」：小数点の後ろの、要らない 0 を出さない
    if count >= 1e4:
        return f"{round(count/1e4, 1):,g}万回"
    return f"{count:,.0f}回"                        # 「.0f」：小数点より下を出さない


def load_name(table):
    """疲労の関数に、片振りと両振りのどちらを選んだかを、結果の表から調べる"""
    if table.loc["sigma_m", "値"] == 0:             # 平均応力が 0 なら、両振り
        return "両振り"
    return "片振り"


def finish_graph(graph, title, subtitle, horizontal_title, vertical_title):
    """題名と軸の名前を付けて、どのグラフも同じ見た目にそろえる"""
    graph.update_layout(
        template="simple_white",                    # 白い背景に、黒い軸
        font_size=16,                               # 文字の大きさ
        title_text=title,                           # 題名
        title_subtitle_text=subtitle,               # 題名の下の、小さい説明
        xaxis_title_text=horizontal_title,          # 横軸の名前
        yaxis_title_text=vertical_title,            # 縦軸の名前
        yaxis_rangemode="tozero",                   # 縦軸を 0 から始める（高さの比で比べられるようにする）
        legend_orientation="h",                     # 線や点の説明を、横に並べる
        legend_yref="container", legend_yanchor="bottom", legend_y=0.02,   # 説明を、グラフの一番下に置く（軸の名前と重ならない）
    )
    return graph


def plot_goodman(table):
    """修正グッドマン線図：この梁の応力が、N 回くり返しても壊れない範囲に入っているかを見る（疲労の関数も入れて計算した表を渡す）"""
    values = table["値"]                                 # 値の列。values["S_f"] のように、変数名で数値を取り出せる
    count = count_text(values["N"])                      # 繰り返し回数（例：100万回）
    load = load_name(table)                              # 片振り か 両振り
    line_end = max(1, values["S_f"])                     # 下の破線の長さ（この梁の点と、壊れる応力の点の、遠い方まで引く）
    # マウスを当てたときに出す文字（<br>：改行。<extra></extra>：右に付く小さい枠を消す）
    hover_text = "%{fullData.name}<br>平均応力 %{x:.3g} [MPa]<br>応力振幅 %{y:.3g} [MPa]<extra></extra>"

    graph = plotly.graph_objects.Figure()                # 何も描いていないグラフを作り、線や点を1つずつ足していく
    graph.add_scatter(                                   # 壊れる境目の線。線より下を塗って、壊れない範囲を示す
        x=[0, values["sigma_B"]], y=[values["sigma_w"], 0], mode="lines",
        line_color=BLUE, line_width=4, fill="tozeroy", fillcolor=LIGHT_BLUE,
        name=f"{count}で壊れる境目（塗った範囲なら壊れない）", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # 原点から、下の2つの点を通る破線
        x=[0, line_end*values["sigma_m"]], y=[0, line_end*values["sigma_a"]], mode="lines",
        line_color=GRAY, line_dash="dash",
        name=f"{load}の線（力を大きくすると、この上を動く）", hoverinfo="skip",     # skip：マウスを当てても、値を出さない（補助の線なので）
    )
    graph.add_scatter(                                   # ちょうど N 回で壊れる点。平均応力も応力振幅も、この梁の S_f 倍になる
        x=[values["S_f"]*values["sigma_m"]], y=[values["S_f"]*values["sigma_a"]], mode="markers",
        marker_color=BLUE, marker_symbol="square", marker_size=14,
        name=f"ちょうど{count}で壊れる応力", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # この梁の点
        x=[values["sigma_m"]], y=[values["sigma_a"]], mode="markers+text",
        marker_color=ORANGE, marker_size=16,
        text=["この梁"], textposition="middle right", textfont_shadow="auto", cliponaxis=False,   # 点の右に書く文字（白く縁取り、端でも切らない）
        name="この梁の応力", hovertemplate=hover_text,
    )
    return finish_graph(
        graph, f"修正グッドマン線図（{load}、{count}）",
        f"疲労破壊に対する安全率 S_f = {values['S_f']:.3g}（1 未満なら途中で壊れる）",
        "平均応力 [MPa]", "応力振幅 [MPa]",
    )


def plot_sn_curve(table):
    """S-N曲線：繰り返し回数ごとの、壊れる応力振幅の線と、この梁の応力振幅を比べる（疲労の関数も入れて計算した表を渡す）"""
    values = table["値"]
    count = count_text(values["N"])
    load = load_name(table)                              # 片振り か 両振り。線は、選んだ方だけを引く
    hover_text = "%{fullData.name}<br>%{x:,.0f} [回]<br>応力振幅 %{y:.3g} [MPa]<extra></extra>"

    # 線を引くための点を計算する
    first_power = 3                                      # 線の左端は、10 の3乗（1000回）
    last_power = max(8, math.log10(values["N"]))         # 線の右端は、10 の8乗（1億回）。N がもっと多ければ、そこまで延ばす
    mean_ratio = values["sigma_m"]/values["sigma_a"]     # 平均応力が、応力振幅の何倍か（片振りは 1、両振りは 0）
    counts = []                                          # 横軸：回数
    amplitudes = []                                      # 縦軸：その回数で壊れる応力振幅
    for step in range(51):                               # 左端から右端までを50等分して、1点ずつ計算する
        N = 10**(first_power + (last_power - first_power)*step/50)
        counts.append(N)
        amplitudes.append(breaking_amplitude(values["a"], values["b"], N, values["sigma_B"], mean_ratio))

    graph = plotly.graph_objects.Figure()
    graph.add_scatter(                                   # 壊れる境目の線。線より下を塗って、壊れない範囲を示す
        x=counts, y=amplitudes, mode="lines",
        line_color=BLUE, line_width=4, line_simplify=False, fill="tozeroy", fillcolor=LIGHT_BLUE,   # simplify=False：点を間引かず、なめらかな線にする
        name=f"{load}で壊れる境目（塗った範囲なら壊れない）", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # 境目の線の上にある点。応力振幅は、この梁の S_f 倍になる
        x=[values["N"]], y=[values["S_f"]*values["sigma_a"]], mode="markers",
        marker_color=BLUE, marker_symbol="square", marker_size=14,
        name=f"ちょうど{count}で壊れる応力振幅", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # この梁の点
        x=[values["N"]], y=[values["sigma_a"]], mode="markers+text",
        marker_color=ORANGE, marker_size=16,
        text=["この梁"], textposition="top right", textfont_shadow="auto", cliponaxis=False,
        name=f"この梁の応力振幅（{count}の所）", hovertemplate=hover_text,
    )
    graph.update_xaxes(                                  # 横軸を対数目盛にして、目盛の数字を日本語で書く
        type="log",
        tickvals=[1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12],
        ticktext=["1千", "1万", "10万", "100万", "1千万", "1億", "10億", "100億", "1千億", "1兆"],
    )
    return finish_graph(
        graph, f"S-N曲線（{load}、{count}）",
        f"疲労破壊に対する安全率 S_f = {values['S_f']:.3g}（1 未満なら途中で壊れる）",
        "繰り返し回数 [回]", "応力振幅 [MPa]",
    )


def plot_safety_factors(tables, dimension_name, target_S, target_S_f):
    """寸法を変えたときの安全率：寸法を1つだけ変えながら計算した表のリストと、変えた寸法の変数名（例："h"）と、安全率の目標を渡す"""
    dimensions = []                                      # 横軸：変えた寸法
    static_factors = []                                  # 縦軸：一発破壊に対する安全率 S
    fatigue_factors = []                                 # 縦軸：疲労破壊に対する安全率 S_f
    for table in tables:                                 # 表を1つずつ取り出して、使う値だけを集める
        dimensions.append(table.loc[dimension_name, "値"])
        static_factors.append(table.loc["S", "値"])
        fatigue_factors.append(table.loc["S_f", "値"])
    meaning = tables[0].loc[dimension_name, "意味"]      # 例：断面の高さ
    unit = tables[0].loc[dimension_name, "単位"]         # 例：[mm]
    both_ends = [min(dimensions), max(dimensions)]       # 目標の横線を引く範囲

    graph = plotly.graph_objects.Figure()
    graph.add_scatter(x=dimensions, y=static_factors, mode="lines+markers", line_color=BLUE, name="S：一発破壊に対する安全率")
    graph.add_scatter(x=both_ends, y=[target_S, target_S], mode="lines", line_color=BLUE, line_dash="dash", name=f"S の目標：{target_S:g}")
    graph.add_scatter(x=dimensions, y=fatigue_factors, mode="lines+markers", line_color=ORANGE, name="S_f：疲労破壊に対する安全率")
    graph.add_scatter(x=both_ends, y=[target_S_f, target_S_f], mode="lines", line_color=ORANGE, line_dash="dash", name=f"S_f の目標：{target_S_f:g}")
    # マウスを当てたときに出す文字を、4本の線にまとめて付ける（{{ }}：f"…" の中で、{ } をそのまま書く）
    graph.update_traces(hovertemplate=f"%{{fullData.name}}<br>{meaning} %{{x:.3g}} {unit}<br>安全率 %{{y:.3g}}<extra></extra>")
    return finish_graph(
        graph, f"{meaning} {dimension_name} を変えたときの安全率",
        "青も橙も、線が同じ色の点線より上にある寸法なら、目標を満たす",
        f"{meaning} {dimension_name} {unit}", "安全率 [-]",
    )


def mark_current_dimension(graph, current_dimension):
    """plot_safety_factors が返したグラフに、今の寸法の所を示す縦の線を足す"""
    graph.add_vline(x=current_dimension, line_color=GRAY, line_width=2, annotation_text=f"今の値 {current_dimension:.3g}")
    return graph


def plot_beam_forces(table, support):
    """梁の図、せん断力図、曲げモーメント図：力が、梁のどこで大きくなるかを見る（support には、計算に使った支え方の関数を、かっこを付けずに渡す）"""
    values = table["値"]
    length = values["l"]
    positions, shear_forces, moments = forces_along_beam(support, length, values["F"])
    largest_moment = max(abs(moment) for moment in moments)               # 一番大きい曲げモーメント（abs：プラスかマイナスかは考えない）
    cantilever = support in [fixed_free, fixed_free_distributed]          # 片持ち梁なら True
    distributed = support in [fixed_free_distributed, supported_supported_distributed, fixed_fixed_distributed]    # 全体に力をかけるなら True

    # 3つの図を、縦に並べる。横軸（左端からの位置）は、3つともそろえる
    graph = plotly.subplots.make_subplots(
        rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.1, row_heights=[0.32, 0.34, 0.34],
        subplot_titles=["", "せん断力図 [N]", "曲げモーメント図 [N·mm]"],
    )

    # 1段目：梁の図。縦の位置は、見た目だけの数字（梁を 0 の高さに置く）
    graph.add_scatter(x=[0, length], y=[0, 0], mode="lines", line_color=BLUE, line_width=8, hoverinfo="skip", row=1, col=1)   # 梁
    if support in [supported_supported, supported_supported_distributed]:    # 両端単純支持梁：下から、三角と丸で支える
        graph.add_scatter(
            x=[0, length], y=[-0.3, -0.3], mode="markers", marker_symbol=["triangle-up", "circle"], marker_size=18,
            marker_color=LIGHT_GRAY, marker_line_color=GRAY, marker_line_width=2, hoverinfo="skip", cliponaxis=False, row=1, col=1,
        )
    else:                                                # 固定：端を、壁に埋め込む
        graph.add_shape(type="rect", x0=-0.05*length, x1=0, y0=-0.7, y1=0.7, fillcolor=LIGHT_GRAY, line_color=GRAY, line_width=2, opacity=1, row=1, col=1)
        if not cantilever:                               # 両端固定梁には、右にも壁がある
            graph.add_shape(type="rect", x0=length, x1=1.05*length, y0=-0.7, y1=0.7, fillcolor=LIGHT_GRAY, line_color=GRAY, line_width=2, opacity=1, row=1, col=1)
    force_text, deflection_text = f"{values['F']:.3g} [N]", f"{values['delta']:.3g} [mm]"
    if distributed:                                      # 全体に力をかける：同じ大きさの矢印を、端から端まで並べる
        for step in range(10):
            position = length*(step + 0.5)/10
            graph.add_annotation(x=position, y=0.1, ax=position, ay=0.9, axref="x", ayref="y", row=1, col=1, text="", arrowhead=2, arrowwidth=2)
        graph.add_annotation(x=length/2, y=0.9, yshift=12, showarrow=False, text=f"合計の押す力 {force_text}、たわみ {deflection_text}", row=1, col=1)
    else:
        if cantilever:                                   # 押す所と、文字を置く向き。片持ち梁は右端を押すので、文字は左へ伸ばす
            pushed_position, text_side = length, "right"
        else:                                            # ほかの梁は、中央を押す
            pushed_position, text_side = length/2, "center"
        graph.add_annotation(                            # 押す力の矢印。ax と ay は、矢印の出発点（axref="x" など：図の目盛で、位置を決める）
            x=pushed_position, y=0.1, ax=pushed_position, ay=1.1, axref="x", ayref="y", row=1, col=1,
            text=f"押す力 {force_text}、たわみ {deflection_text}", xanchor=text_side, arrowhead=2, arrowwidth=3,
        )
    graph.add_annotation(                                # 長さの矢印（arrowside：両側に矢じりを付ける）
        x=length, y=-1, ax=0, ay=-1, axref="x", ayref="y", row=1, col=1,
        text="", arrowhead=2, startarrowhead=2, arrowside="end+start", arrowcolor=GRAY,
    )
    graph.add_annotation(x=length/2, y=-1, yshift=-14, showarrow=False, text=f"長さ {length:.3g} [mm]", row=1, col=1)

    # 2段目：せん断力図、3段目：曲げモーメント図
    for row, heights, meaning, unit in [[2, shear_forces, "せん断力", "[N]"], [3, moments, "曲げモーメント", "[N·mm]"]]:
        graph.add_scatter(
            x=positions, y=heights, mode="lines", line_color=BLUE, line_width=3, fill="tozeroy", fillcolor=LIGHT_BLUE, row=row, col=1,
            hovertemplate=f"左端から %{{x:.3g}} [mm]<br>{meaning} %{{y:.3g}} {unit}<extra></extra>",
        )
        graph.update_yaxes(zeroline=True, zerolinecolor=GRAY, row=row, col=1)      # 0 の高さに、横線を引く
    for position, moment in zip(positions, moments):     # 曲げモーメントが一番大きい所に、印を付ける（zip：位置と曲げモーメントを、1組ずつ取り出す）
        if abs(moment) == largest_moment:
            graph.add_scatter(x=[position], y=[moment], mode="markers", marker_color=ORANGE, marker_size=14, hoverinfo="skip", cliponaxis=False, row=3, col=1)

    graph.update_xaxes(range=[-0.08*length, 1.08*length])                # 壁や印が切れないように、左右を少し空ける
    graph.update_xaxes(title_text="左端からの位置 [mm]", row=3, col=1)
    graph.update_xaxes(visible=False, row=1, col=1)      # 梁の図には、軸を出さない
    graph.update_yaxes(visible=False, range=[-1.5, 1.4], row=1, col=1)
    graph.update_layout(
        template="simple_white", font_size=16, height=640, showlegend=False,
        title_text="せん断力図と、曲げモーメント図",
        title_subtitle_text=f"橙の点：曲げモーメントが最大（{largest_moment:.3g} [N·mm]）",
    )
    return graph
