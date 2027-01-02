# /// script
# dependencies = ["sympy", "pandas", "plotly>=6"]
# ///
# 上の3行は、Web ページ用の印。計算とグラフに使うライブラリを、ここを読んだ marimo が、ページに入れる（書き忘れると、ページが真っ白になる）
"""梁の計算（SymPy で式を立てて解き、結果を pandas の表にする。疲労破壊も計算する）

使い方は example.py に、ファイルの分け方は README.md の「フォルダ構成」に書いてある。
"""
# このファイルは、「import tawami」と書いたときに最初に動く
# 分けたファイルの中身をここに集めて、tawami.sections.rectangle ではなく、tawami.rectangle と短く書けるようにする
from tawami.variables import unknown1, unknown2, unknown3, unknown4             # 知りたい値に書く変数
from tawami.sections import rectangle, hollow_rectangle, circle, hollow_circle, ellipse, triangle, trapezoid    # 断面（基本の形）
from tawami.sections import t_shape, inverted_u_shape, inverted_l_shape, i_shape, h_shape, c_shape              # 断面（板を組み合わせた形）
from tawami.supports import fixed_free, fixed_fixed, supported_supported        # 梁の支え方（1か所を押す）
from tawami.supports import fixed_free_distributed, fixed_fixed_distributed, supported_supported_distributed    # 梁の支え方（全体に力をかける）
from tawami.strength import bending_stress                                      # 応力（一発破壊）
from tawami.fatigue import fatigue_one_way, fatigue_two_way                     # 疲労破壊（片振りと両振り）
from tawami.solver import calculate_beam                                        # 計算だけをする
from tawami.advice import judge_beam                                            # 壊れるかどうかを判定する
from tawami.report import show_result, solve_beam                               # 表示だけ、計算と表示（判定と直し方も）の両方
from tawami.plots import plot_goodman, plot_sn_curve, plot_safety_factors, plot_beam_forces    # グラフ
