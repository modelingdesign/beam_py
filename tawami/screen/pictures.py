"""操作画面で、断面と支え方を選ぶときに押す絵と、断面の寸法の図

SVG という、図形を文字で書く形式を使う。位置は、左上から右へ x、下へ y で数える。
  rect：長方形、circle：円、text：文字
  path：線。M x y：ここへ移る、L x y：ここまで直線を引く、H x と V y：横か縦に、ここまで直線を引く、Q と C：ここまで曲線を引く、Z：始点に戻って閉じる
"""
import tawami    # 断面の関数

# 図形の色と太さ（解説の図と同じ色にしている）
SECTION = 'fill="#cfdcec" stroke="#1f5fa8" stroke-width="2"'                         # 断面：薄い青に、青い縁
HOLE = 'fill="#ffffff" stroke="#1f5fa8" stroke-width="2"'                            # 断面の穴：白に、青い縁
GUIDE = 'stroke="#6b6b6b" stroke-width="1" stroke-dasharray="2 3"'                   # 寸法を測る所から、寸法の線まで引く補助の線：灰色の点線
WALL = 'fill="#d9d9d9" stroke="#6b6b6b" stroke-width="1.5"'                          # 壁と支え：薄い灰色
BEAM = 'fill="none" stroke="#1f5fa8" stroke-width="5"'                               # たわんだ梁：太い青
STRAIGHT = 'stroke="#6b6b6b" stroke-width="1.5" stroke-dasharray="5 4"'              # たわむ前の梁：灰色の破線
FORCE = 'fill="none" stroke="#000000" stroke-width="2.5"'                            # 押す力の矢印：黒
SIZE = 'fill="none" stroke="#6b6b6b" stroke-width="1.5"'                             # 寸法の線：灰色
LETTER = 'font-size="14" font-style="italic" text-anchor="middle"'                   # 寸法の記号：斜体（text-anchor="middle"：x を、文字の中央に合わせる）


def draw_picture(shapes, width, height, area=None):
    """図形を書いた文字を受け取り、1枚の絵にして返す

    width、height：画面での大きさ。area：図形のうち、絵に入れる範囲を「左 上 幅 高さ」で書く（書かなければ、左上から、画面と同じ大きさの範囲）
    """
    one_line = " ".join(shapes.split())    # 改行と字下げを、1つの空白にまとめる（字下げがあると、marimo がプログラムの文と間違えて、そのまま表示する）
    return f'<svg class="choice" width="{width}" height="{height}" viewBox="{area or f"0 0 {width} {height}"}">{one_line}</svg>'    # class="choice"：app.css で見た目を決めるための目印


def letter(from_left, from_top, symbol, small=""):
    """寸法の記号を書く（from_left、from_top：左と上からの位置、small：右下に付ける、小さい文字）"""
    return f'<text x="{from_left}" y="{from_top}" {LETTER}>{symbol}<tspan dy="4" font-size="10">{small}</tspan></text>'


# 断面の形。どれも、左40、右140、上40、下110 の範囲に収まるように描く
RECTANGLE = f'<path d="M 40 40 H 140 V 110 H 40 Z" {SECTION}/>'
HOLLOW_RECTANGLE = f'{RECTANGLE}<path d="M 64 58 H 116 V 92 H 64 Z" {HOLE}/>'
CIRCLE = f'<circle cx="90" cy="75" r="35" {SECTION}/>'
HOLLOW_CIRCLE = f'{CIRCLE}<circle cx="90" cy="75" r="19" {HOLE}/>'
ELLIPSE = f'<ellipse cx="90" cy="75" rx="50" ry="35" {SECTION}/>'
TRIANGLE = f'<path d="M 40 110 L 90 40 L 140 110 Z" {SECTION}/>'
TRAPEZOID = f'<path d="M 40 110 L 62 40 H 118 L 140 110 Z" {SECTION}/>'
T_SHAPE = f'<path d="M 40 40 H 140 V 58 H 99 V 110 H 81 V 58 H 40 Z" {SECTION}/>'
INVERTED_U_SHAPE = f'<path d="M 40 40 H 140 V 110 H 122 V 58 H 58 V 110 H 40 Z" {SECTION}/>'
INVERTED_L_SHAPE = f'<path d="M 40 40 H 140 V 58 H 58 V 110 H 40 Z" {SECTION}/>'
I_SHAPE = f'<path d="M 40 40 H 140 V 58 H 99 V 92 H 140 V 110 H 40 V 92 H 81 V 58 H 40 Z" {SECTION}/>'
H_SHAPE = f'<path d="M 40 40 H 58 V 66 H 122 V 40 H 140 V 110 H 122 V 84 H 58 V 110 H 40 Z" {SECTION}/>'
C_SHAPE = f'<path d="M 40 40 H 140 V 58 H 58 V 92 H 140 V 110 H 40 Z" {SECTION}/>'


def section_button(shape, shape_name):
    """断面を選ぶボタンの、絵と名前：形だけを、小さく描く"""
    return f'{draw_picture(shape, width=40, height=29, area="36 36 108 78")}<small>{shape_name}</small>'


def section_drawing(shape, sizes):
    """断面の寸法の図：形に、押す力の矢印と、寸法の線（sizes）を描き足す。押す力の矢印は、どちらが高さなのかが分かるようにするため"""
    return draw_picture(f'{shape}<path d="M 90 4 L 90 22 M 85 17 L 90 23 L 95 17" {FORCE}/>{sizes}', width=180, height=150)


# 寸法の線
WIDTH = f'<path d="M 40 126 H 140 M 40 121 V 131 M 140 121 V 131" {SIZE}/>{letter(90, 143, "w")}'                     # 幅 w：下
HEIGHT = f'<path d="M 154 40 V 110 M 149 40 H 159 M 149 110 H 159" {SIZE}/>'                                          # 高さの線：右
BOX = WIDTH + HEIGHT + letter(167, 79, "h")                                                                          # 幅 w と、高さ h
FLAT = f'<path d="M 28 40 V 58 M 23 40 H 33 M 23 58 H 33" {SIZE}/>{letter(12, 52, "t", "f")}'                         # 横の板の厚み t_f：左上
CENTER_WALL = f'<path d="M 64 {{middle}} H 80 M 75 {{top}} L 80 {{middle}} L 75 {{low}} M 116 {{middle}} H 100 M 105 {{top}} L 100 {{middle}} L 105 {{low}}" {SIZE}/>'    # 真ん中の縦の板を、両側から矢印ではさむ
LEFT_WALL = f'<path d="M 23 {{middle}} H 39 M 34 {{top}} L 39 {{middle}} L 34 {{low}} M 75 {{middle}} H 59 M 64 {{top}} L 59 {{middle}} L 64 {{low}}" {SIZE}/>'           # 左端の縦の板を、両側から矢印ではさむ


def wall_thickness(arrows, from_top, letter_from_left):
    """縦の板の厚み t_w を示す線（arrows：CENTER_WALL か LEFT_WALL、from_top：上からの位置、letter_from_left：記号の、左からの位置）"""
    return arrows.format(middle=from_top, top=from_top - 4, low=from_top + 4) + letter(letter_from_left, from_top + 4, "t", "w")


# 断面の寸法の図：{断面の関数: 図}
DRAWINGS = {
    tawami.rectangle: section_drawing(RECTANGLE, BOX),
    tawami.hollow_rectangle: section_drawing(HOLLOW_RECTANGLE, f"""
        {HEIGHT}{letter(167, 79, "h")}
        <path d="M 28 58 V 92 M 23 58 H 33 M 23 92 H 33" {SIZE}/><path d="M 33 58 H 64 M 33 92 H 64" {GUIDE}/>{letter(12, 79, "h", "in")}
        <path d="M 64 119 H 116 M 64 115 V 123 M 116 115 V 123" {SIZE}/><path d="M 64 92 V 115 M 116 92 V 115" {GUIDE}/>{letter(130, 123, "w", "in")}
        <path d="M 40 134 H 140 M 40 129 V 139 M 140 129 V 139" {SIZE}/>{letter(90, 148, "w")}
    """),
    tawami.circle: section_drawing(CIRCLE, HEIGHT + letter(167, 79, "d")),
    tawami.hollow_circle: section_drawing(HOLLOW_CIRCLE, f"""
        {HEIGHT}{letter(167, 79, "d")}
        <path d="M 28 56 V 94 M 23 56 H 33 M 23 94 H 33" {SIZE}/><path d="M 33 56 H 90 M 33 94 H 90" {GUIDE}/>{letter(12, 79, "d", "in")}
    """),
    tawami.ellipse: section_drawing(ELLIPSE, BOX),
    tawami.triangle: section_drawing(TRIANGLE, BOX),
    tawami.trapezoid: section_drawing(TRAPEZOID, f'{BOX}<path d="M 62 31 H 118 M 62 27 V 35 M 118 27 V 35" {SIZE}/>{letter(142, 32, "w", "narrow")}'),
    tawami.t_shape: section_drawing(T_SHAPE, BOX + FLAT + wall_thickness(CENTER_WALL, 96, 128)),
    tawami.inverted_u_shape: section_drawing(INVERTED_U_SHAPE, BOX + FLAT + wall_thickness(LEFT_WALL, 96, 88)),
    tawami.inverted_l_shape: section_drawing(INVERTED_L_SHAPE, BOX + FLAT + wall_thickness(LEFT_WALL, 96, 88)),
    tawami.i_shape: section_drawing(I_SHAPE, BOX + FLAT + wall_thickness(CENTER_WALL, 75, 128)),
    tawami.h_shape: section_drawing(H_SHAPE, f'{BOX}<path d="M 90 66 V 84 M 85 66 H 95 M 85 84 H 95" {SIZE}/>{letter(106, 78, "t", "f")}' + wall_thickness(LEFT_WALL, 99, 88)),
    tawami.c_shape: section_drawing(C_SHAPE, BOX + FLAT + wall_thickness(LEFT_WALL, 75, 88)),
}

# 支え方の絵。押す所と、長さ l、たわみ量 δ がどこなのかが分かるようにする
BEAM_SIZES = f"""
    <path d="M 20 34 L 132 34" {STRAIGHT}/>
    <path d="M 20 76 L 132 76 M 20 71 L 20 81 M 132 71 L 132 81" {SIZE}/>{letter(76, 92, "l")}
"""
TIP_FORCE = f'<path d="M 132 2 L 132 28 M 127 23 L 132 29 L 137 23" {FORCE}/>{letter(120, 16, "F")}'      # 先端を押す力
CENTER_FORCE = f'<path d="M 76 2 L 76 28 M 71 23 L 76 29 L 81 23" {FORCE}/>{letter(64, 16, "F")}'         # 中央を押す力
ARROWS = " ".join(f"M {left} 6 L {left} 28 M {left - 4} 24 L {left} 28 L {left + 4} 24" for left in [24, 50, 76, 102, 128])    # 端から端まで並べた、下向きの矢印
WHOLE_FORCE = f'<path d="M 24 6 L 128 6 {ARROWS}" {FORCE.replace("2.5", "1.5")}/>{letter(63, 22, "F")}'  # 全体にかける力（矢印が多いので、細くする）
TIP_DEFLECTION = f'<path d="M 132 36 L 132 54" {SIZE}/>{letter(142, 50, "δ")}'
CENTER_DEFLECTION = f'<path d="M 76 36 L 76 53" {SIZE}/>{letter(86, 50, "δ")}'
LEFT_FIXED = f"""
    <rect x="8" y="12" width="12" height="46" {WALL}/>{BEAM_SIZES}
    <path d="M 20 34 Q 80 34 132 58" {BEAM}/>{TIP_DEFLECTION}
"""
BOTH_SUPPORTED = f"""
    <path d="M 20 36 L 11 54 L 29 54 Z" {WALL}/><circle cx="132" cy="45" r="9" {WALL}/>{BEAM_SIZES}
    <path d="M 20 34 Q 76 82 132 34" {BEAM}/>{CENTER_DEFLECTION}
"""
BOTH_FIXED = f"""
    <rect x="8" y="12" width="12" height="46" {WALL}/><rect x="132" y="12" width="12" height="46" {WALL}/>{BEAM_SIZES}
    <path d="M 20 34 C 46 34 50 58 76 58 C 102 58 106 34 132 34" {BEAM}/>{CENTER_DEFLECTION}
"""
FIXED_FREE = draw_picture(LEFT_FIXED + TIP_FORCE, width=98, height=62, area="0 0 152 96")
SUPPORTED_SUPPORTED = draw_picture(BOTH_SUPPORTED + CENTER_FORCE, width=98, height=62, area="0 0 152 96")
FIXED_FIXED = draw_picture(BOTH_FIXED + CENTER_FORCE, width=98, height=62, area="0 0 152 96")
FIXED_FREE_DISTRIBUTED = draw_picture(LEFT_FIXED + WHOLE_FORCE, width=98, height=62, area="0 0 152 96")
SUPPORTED_SUPPORTED_DISTRIBUTED = draw_picture(BOTH_SUPPORTED + WHOLE_FORCE, width=98, height=62, area="0 0 152 96")
FIXED_FIXED_DISTRIBUTED = draw_picture(BOTH_FIXED + WHOLE_FORCE, width=98, height=62, area="0 0 152 96")
