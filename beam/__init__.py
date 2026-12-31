"""梁の計算（SymPy で式を立てて解き、結果を pandas の表にする。疲労破壊も計算する）

使い方は example.py に、ファイルの分け方は README.md の「フォルダ構成」に書いてある。
"""
# このファイルは、「import beam」と書いたときに最初に動く
# 分けたファイルの中身をここに集めて、beam.sections.rectangle ではなく、beam.rectangle と短く書けるようにする
from beam.variables import unknown1, unknown2, unknown3                         # 知りたい値に書く変数
from beam.sections import rectangle, hollow_rectangle, circle, hollow_circle    # 断面
from beam.supports import fixed_free, fixed_fixed, supported_supported          # 梁の支え方
from beam.strength import bending_stress                                        # 応力（一発破壊）
from beam.fatigue import fatigue_one_way, fatigue_two_way                       # 疲労破壊（片振りと両振り）
from beam.solver import calculate_beam, show_result, solve_beam                 # 計算だけ、表示だけ、計算と表示の両方
from beam.plots import plot_goodman, plot_sn_curve, plot_safety_factors        # グラフ
