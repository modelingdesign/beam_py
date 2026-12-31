"""梁の計算の使用例（「python example.py」で実行する）

断面、梁、応力、疲労を1つずつ選び、分かっている値には数値を、知りたい値には unknown1、unknown2、unknown3 を書く。
unknown の数は、部品の数より1つ少なくする（断面と梁だけなら1つ、応力も書くなら2つ、疲労も書くなら3つ）。
変数は省略せずに全部書く。要らない部品は、その行を書かない（疲労を書くときは、応力も書く）。

断面：rectangle（長方形）、hollow_rectangle（中空長方形）、circle（円形）、hollow_circle（中空円形）
梁　：fixed_free（片持ち梁）、fixed_fixed（両端固定梁）、supported_supported（両端単純支持梁）
応力：bending_stress（曲げ応力と、一発破壊に対する安全率）
疲労：fatigue（疲労破壊に対する安全率と、壊れるまでの回数）
"""
from beam import *    # beam フォルダの部品を、まとめて読み込む（* は「全部」。beam.rectangle ではなく、rectangle と書ける）

# 使い方1：長方形断面の片持ち梁で、押す力 F と、一発破壊と疲労破壊に対する安全率 S と S_f を求める（材料はABS樹脂）
solve_beam(
    rectangle(w=5, h=0.7),
    fixed_free(E=2300, l=15, delta=2, F=unknown1),
    bending_stress(sigma_B=45, S=unknown2),
    fatigue(a=1.9, b=0.15, N=1e6, S_f=unknown3),
)

# 使い方2：同じ梁が、何回で壊れるかを求める（ちょうど壊れるので、S_f は 1）
solve_beam(
    rectangle(w=5, h=0.7),
    fixed_free(E=2300, l=15, delta=2, F=unknown1),
    bending_stress(sigma_B=45, S=unknown2),
    fatigue(a=1.9, b=0.15, N=unknown3, S_f=1),
    show_figure=False,
)

# 使い方3：100万回押しても、疲労破壊に対する安全率が 1.5 になる断面の高さ h を求める
solve_beam(
    rectangle(w=5, h=unknown1),
    fixed_free(E=2300, l=15, delta=2, F=unknown2),
    bending_stress(sigma_B=45, S=unknown3),
    fatigue(a=1.9, b=0.15, N=1e6, S_f=1.5),
    show_figure=False,
)
