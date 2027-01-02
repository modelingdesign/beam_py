"""梁の計算の使用例（「python example.py」で実行する。計算結果を表示し、グラフをブラウザで開く）

断面、梁、応力、疲労の関数を1つずつ選んで並べ、分かっている値には数値を、知りたい値には unknown1、unknown2、unknown3 を書く。
unknown は、1つの関数に1つまで。全部の数は、関数の数より1つ少なくする（断面と梁だけなら1つ、応力も書くなら2つ、疲労も書くなら3つ）。
1つ多く書くと、2つの安全率が、どちらも目標以上になる値を求める（使い方6）。
変数は省略せずに全部書く。要らない関数は、その行を書かない（疲労を書くときは、応力も書く）。

断面：rectangle（長方形）、hollow_rectangle（中空長方形）、circle（円形）、hollow_circle（中空円形）、
　　　ellipse（楕円形）、triangle（三角形）、trapezoid（台形）、
　　　t_shape（T字形）、inverted_u_shape（逆U字形）、inverted_l_shape（逆L字形）、i_shape（I字形）、h_shape（H字形）、c_shape（コの字形）
梁　：fixed_free（片持ち梁）、fixed_fixed（両端固定梁）、supported_supported（両端単純支持梁）
　　　全体に力をかけるときは、後ろに _distributed を付ける（例：fixed_free_distributed）
応力：bending_stress（曲げ応力と、一発破壊に対する安全率）
疲労：fatigue_one_way（片振り。押しボタンのように、片側だけに力をかけて離す場合）、
　　　fatigue_two_way（両振り。左右に倒すレバーのように、反対側にも同じ力をかける場合）
　　　どちらも、疲労破壊に対する安全率と、壊れるまでの回数を求める
"""
from tawami import *    # tawami フォルダの関数と変数を、まとめて読み込む（* は「全部」。tawami.rectangle ではなく、rectangle と書ける）

# 使い方1：長方形断面の片持ち梁で、押す力 F と、一発破壊と疲労破壊（片振り）に対する安全率 S と S_f を求める（材料はABS樹脂）
# 答えの下に、壊れるかどうかの判定と、直し方（どこを、どちらへ、いくつまで変えればよいか）も表示される
result = solve_beam(
    rectangle(w=5, h=0.7),
    fixed_free(E=2300, l=15, delta=2, F=unknown1),
    bending_stress(sigma_B=45, S=unknown2),
    fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown3),
)
plot_goodman(result).show()      # 修正グッドマン線図を、ブラウザで開く

# 使い方2：同じ梁が、何回で壊れるかを求める（ちょうど壊れるので、S_f は 1）
result = solve_beam(
    rectangle(w=5, h=0.7),
    fixed_free(E=2300, l=15, delta=2, F=unknown1),
    bending_stress(sigma_B=45, S=unknown2),
    fatigue_one_way(a=1.9, b=0.15, N=unknown3, S_f=1),
    show_figure=False,
)
plot_sn_curve(result).show()     # S-N曲線を、ブラウザで開く

# 使い方3：100万回押しても、疲労破壊に対する安全率が 1.5 になる断面の高さ h を求める
solve_beam(
    rectangle(w=5, h=unknown1),
    fixed_free(E=2300, l=15, delta=2, F=unknown2),
    bending_stress(sigma_B=45, S=unknown3),
    fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=1.5),
    show_figure=False,
)

# 使い方4：断面の高さ h を変えると、安全率がどう変わるかを、グラフで見る（使い方3の答えの前後も分かる）
tables = []                                                      # 計算した表を入れるリスト
for height in [0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8]:   # 高さを1つずつ取り出して、くり返し計算する
    table, answer_names = calculate_beam(                        # calculate_beam は、計算だけをして、結果を表示しない
        rectangle(w=5, h=height),
        fixed_free(E=2300, l=15, delta=2, F=unknown1),
        bending_stress(sigma_B=45, S=unknown2),
        fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown3),
    )
    tables.append(table)                                         # 表をリストに足す
plot_safety_factors(tables, "h", target_S=2, target_S_f=1.5).show()

# 使い方5：使い方1の梁を、反対側にも同じだけ押す場合（両振り）。fatigue_one_way を、fatigue_two_way に替える
# a と b も、両振り用の値に替える（ABS樹脂は、両振り用の値が無いので、使い方1と同じ値のまま。解説の6.1節）
result = solve_beam(
    rectangle(w=5, h=0.7),
    fixed_free(E=2300, l=15, delta=2, F=unknown1),
    bending_stress(sigma_B=45, S=unknown2),
    fatigue_two_way(a=1.9, b=0.15, N=1e6, S_f=unknown3),
    show_figure=False,
)
plot_sn_curve(result).show()     # 両振りのS-N曲線を、ブラウザで開く

# 使い方6：2つの安全率が、どちらも目標以上になる、断面の高さ h を求める（厳しい方の安全率が、ちょうど目標になる）
# 知りたい値は、高さ h、押す力 F、2つの安全率の4つ。関数の数と同じだけ unknown を書くと、安全率の目標を使って解く
solve_beam(
    rectangle(w=5, h=unknown1),
    fixed_free(E=2300, l=15, delta=2, F=unknown2),
    bending_stress(sigma_B=45, S=unknown3),
    fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown4),
    target_S=2, target_S_f=1.5,  # 安全率の目標（書かなければ、この値になる）
    show_figure=False,
)
