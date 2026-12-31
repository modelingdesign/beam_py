"""グラフを作る

どの関数も、計算の結果の表を渡すと、グラフを返す（画面には出さない）。
ブラウザで見るときは、plot_goodman(result).show() のように、後ろに .show() を付ける。操作画面には、返ってきたグラフをそのまま置ける。
"""
import math                                       # 対数の計算に使う
import plotly.graph_objects                       # グラフを描くライブラリ。使うときは、plotly.graph_objects.Figure のように書く
from beam.strength import breaking_amplitudes     # S-N曲線の線を引くための計算

# グラフの色（解説の図と同じ色にしている）
BLUE = "#1f5fa8"
LIGHT_BLUE = "#e8eef6"
ORANGE = "#c4510a"
GRAY = "#6b6b6b"


def count_text(count):
    """回数を、読みやすい文字にする（例：1000000 → 100万回）"""
    if count >= 1e8:
        return f"{round(count/1e8, 1):,g}億回"      # 「,」：3桁ごとに区切る。「g」：小数点の後ろの、要らない 0 を出さない
    if count >= 1e4:
        return f"{round(count/1e4, 1):,g}万回"
    return f"{count:,.0f}回"                        # 「.0f」：小数点より下を出さない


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
    """修正グッドマン線図：この梁の応力が、N 回押しても壊れない範囲に入っているかを見る（疲労の部品も入れて計算した表を渡す）"""
    values = table["値"]                                 # 値の列。values["S_f"] のように、変数名で数値を取り出せる
    count = count_text(values["N"])                      # 押す回数（例：100万回）
    beam_stress = values["sigma"]/2                      # 片振りなので、平均応力も応力振幅も、曲げ応力 sigma の半分
    breaking_stress = values["S_f"]*beam_stress          # ちょうど N 回で壊れるときの、平均応力と応力振幅
    line_end = max(beam_stress, breaking_stress)         # 片振りの線の終わり（2つの点の、遠い方）
    # マウスを当てたときに出す文字（<br>：改行。<extra></extra>：右に付く小さい枠を消す）
    hover_text = "%{fullData.name}<br>平均応力 %{x:.3g} [MPa]<br>応力振幅 %{y:.3g} [MPa]<extra></extra>"

    graph = plotly.graph_objects.Figure()                # 何も描いていないグラフを作り、線や点を1つずつ足していく
    graph.add_scatter(                                   # 壊れる境目の線。線より下を塗って、壊れない範囲を示す
        x=[0, values["sigma_B"]], y=[values["sigma_w"], 0], mode="lines",
        line_color=BLUE, line_width=4, fill="tozeroy", fillcolor=LIGHT_BLUE,
        name=f"{count}で壊れる境目（塗った範囲なら壊れない）", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # 片振りの線。原点から、下の2つの点を通る
        x=[0, line_end], y=[0, line_end], mode="lines",
        line_color=GRAY, line_dash="dash",
        name="片振りの線（平均応力と応力振幅が同じ）", hoverinfo="skip",     # skip：マウスを当てても、値を出さない（補助の線なので）
    )
    graph.add_scatter(                                   # 境目の線の上にある点
        x=[breaking_stress], y=[breaking_stress], mode="markers",
        marker_color=BLUE, marker_symbol="square", marker_size=14,
        name=f"ちょうど{count}で壊れる応力", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # この梁の点
        x=[beam_stress], y=[beam_stress], mode="markers+text",
        marker_color=ORANGE, marker_size=16,
        text=["この梁"], textposition="middle right", textfont_shadow="auto", cliponaxis=False,   # 点の右に書く文字（白く縁取り、端でも切らない）
        name="この梁の応力", hovertemplate=hover_text,
    )
    return finish_graph(
        graph, f"修正グッドマン線図（{count}押す場合）",
        f"疲労破壊に対する安全率 S_f = {values['S_f']:.3g}（1 未満なら途中で壊れる）",
        "平均応力 [MPa]", "応力振幅 [MPa]",
    )


def plot_sn_curve(table):
    """S-N曲線：押す回数ごとの、壊れる応力振幅の線と、この梁の応力振幅を比べる（疲労の部品も入れて計算した表を渡す）"""
    values = table["値"]
    count = count_text(values["N"])
    beam_amplitude = values["sigma"]/2                   # この梁の応力振幅
    breaking_amplitude = values["S_f"]*beam_amplitude    # ちょうど N 回で壊れる応力振幅
    hover_text = "%{fullData.name}<br>%{x:,.0f} [回]<br>応力振幅 %{y:.3g} [MPa]<extra></extra>"

    # 線を引くための点を計算する
    first_power = 3                                      # 線の左端は、10 の3乗（1000回）
    last_power = max(8, math.log10(values["N"]))         # 線の右端は、10 の8乗（1億回）。N がもっと多ければ、そこまで延ばす
    counts = []                                          # 横軸：回数
    two_way_amplitudes = []                              # 縦軸：両振りで壊れる応力振幅
    one_way_amplitudes = []                              # 縦軸：片振りで壊れる応力振幅
    for step in range(51):                               # 左端から右端までを50等分して、1点ずつ計算する
        N = 10**(first_power + (last_power - first_power)*step/50)
        two_way, one_way = breaking_amplitudes(values["a"], values["b"], N, values["sigma_B"])
        counts.append(N)
        two_way_amplitudes.append(two_way)
        one_way_amplitudes.append(one_way)

    graph = plotly.graph_objects.Figure()
    graph.add_scatter(                                   # 片振りの線。線より下を塗って、壊れない範囲を示す
        x=counts, y=one_way_amplitudes, mode="lines",
        line_color=BLUE, line_width=4, line_simplify=False, fill="tozeroy", fillcolor=LIGHT_BLUE,   # simplify=False：点を間引かず、なめらかな線にする
        name="片振りで壊れる境目（塗った範囲なら壊れない）", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # 両振りの線
        x=counts, y=two_way_amplitudes, mode="lines",
        line_color=GRAY, line_simplify=False,
        name="両振りで壊れる境目（材料のS-N曲線）", hoverinfo="skip",
    )
    graph.add_scatter(                                   # 片振りの線の上にある点
        x=[values["N"]], y=[breaking_amplitude], mode="markers",
        marker_color=BLUE, marker_symbol="square", marker_size=14,
        name=f"ちょうど{count}で壊れる応力振幅", hovertemplate=hover_text,
    )
    graph.add_scatter(                                   # この梁の点
        x=[values["N"]], y=[beam_amplitude], mode="markers+text",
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
        graph, f"S-N曲線（{count}押す場合）",
        f"疲労破壊に対する安全率 S_f = {values['S_f']:.3g}（1 未満なら途中で壊れる）",
        "押す回数 [回]", "応力振幅 [MPa]",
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
    graph.add_scatter(x=both_ends, y=[target_S, target_S], mode="lines", line_color=BLUE, line_dash="dash", name=f"S の目標：{target_S}")
    graph.add_scatter(x=dimensions, y=fatigue_factors, mode="lines+markers", line_color=ORANGE, name="S_f：疲労破壊に対する安全率")
    graph.add_scatter(x=both_ends, y=[target_S_f, target_S_f], mode="lines", line_color=ORANGE, line_dash="dash", name=f"S_f の目標：{target_S_f}")
    # マウスを当てたときに出す文字を、4本の線にまとめて付ける（{{ }}：f"…" の中で、{ } をそのまま書く）
    graph.update_traces(hovertemplate=f"%{{fullData.name}}<br>{meaning} %{{x:.3g}} {unit}<br>安全率 %{{y:.3g}}<extra></extra>")
    return finish_graph(
        graph, f"{meaning} {dimension_name} を変えたときの安全率",
        "青も橙も、線が同じ色の点線より上にある寸法なら、目標を満たす",
        f"{meaning} {dimension_name} {unit}", "安全率 [-]",
    )
