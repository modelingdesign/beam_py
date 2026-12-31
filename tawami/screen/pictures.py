"""操作画面に出す絵（断面と支え方を選ぶときに押す絵と、部品を梁に見立てる例の絵）

SVG という、図形を文字で書く形式を使う。位置は、左上から右へ x、下へ y で数える。
  rect：長方形、circle：円、text：文字
  path：線。M x y：ここへ移る、L x y：ここまで直線を引く、Q と C：ここまで曲線を引く、Z：始点に戻って閉じる
"""

# 図形の色と太さ（解説の図と同じ色にしている）
SECTION = 'fill="#cfdcec" stroke="#1f5fa8" stroke-width="2"'                         # 断面：薄い青に、青い縁
HOLE = 'fill="#ffffff" stroke="#1f5fa8" stroke-width="2"'                            # 断面の穴：白に、青い縁
WALL = 'fill="#d9d9d9" stroke="#6b6b6b" stroke-width="1.5"'                          # 壁と支え：薄い灰色
BEAM = 'fill="none" stroke="#1f5fa8" stroke-width="5"'                               # たわんだ梁：太い青
STRAIGHT = 'stroke="#6b6b6b" stroke-width="1.5" stroke-dasharray="5 4"'              # たわむ前の梁：灰色の破線
FORCE = 'fill="none" stroke="#000000" stroke-width="2.5"'                            # 押す力の矢印：黒
SIZE = 'fill="none" stroke="#6b6b6b" stroke-width="1.5"'                             # 寸法の線：灰色
LETTER = 'font-size="14" font-style="italic" text-anchor="middle"'                   # 寸法の記号：斜体（text-anchor="middle"：x を、文字の中央に合わせる）
WORD = 'font-size="12" text-anchor="middle"'                                         # 説明の文字


def draw_picture(shapes, width, css_class):
    """図形を書いた文字を受け取り、1枚の絵にして返す（css_class は、app.css で見た目を決めるための目印。choice：選ぶボタンの絵、model：見立ての絵）"""
    one_line = " ".join(shapes.split())    # 改行と字下げを、1つの空白にまとめる（字下げがあると、marimo がプログラムの文と間違えて、そのまま表示する）
    return f'<svg class="{css_class}" width="{width}" height="96" viewBox="0 0 {width} 96">{one_line}</svg>'


# 断面の絵。押す力の矢印を描いて、どちらが高さなのかが分かるようにする
RECTANGLE_SIZES = f"""
    <path d="M 46 2 L 46 16 M 41 11 L 46 17 L 51 11" {FORCE}/>
    <path d="M 8 72 L 84 72 M 8 67 L 8 77 M 84 67 L 84 77" {SIZE}/><text x="46" y="90" {LETTER}>w</text>
    <path d="M 93 22 L 93 62 M 88 22 L 98 22 M 88 62 L 98 62" {SIZE}/><text x="104" y="47" {LETTER}>h</text>
"""
CIRCLE_SIZES = f"""
    <path d="M 46 2 L 46 16 M 41 11 L 46 17 L 51 11" {FORCE}/>
    <path d="M 84 22 L 84 78 M 79 22 L 89 22 M 79 78 L 89 78" {SIZE}/><text x="97" y="55" {LETTER}>d</text>
"""
RECTANGLE = draw_picture(f"""
    <rect x="8" y="22" width="76" height="40" {SECTION}/>{RECTANGLE_SIZES}
""", width=112, css_class="choice")
HOLLOW_RECTANGLE = draw_picture(f"""
    <rect x="8" y="22" width="76" height="40" {SECTION}/>
    <rect x="24" y="32" width="44" height="20" {HOLE}/><text x="46" y="46" {WORD}>穴</text>{RECTANGLE_SIZES}
""", width=112, css_class="choice")
CIRCLE = draw_picture(f"""
    <circle cx="46" cy="50" r="28" {SECTION}/>{CIRCLE_SIZES}
""", width=112, css_class="choice")
HOLLOW_CIRCLE = draw_picture(f"""
    <circle cx="46" cy="50" r="28" {SECTION}/>
    <circle cx="46" cy="50" r="15" {HOLE}/><text x="46" y="54" {WORD}>穴</text>{CIRCLE_SIZES}
""", width=112, css_class="choice")

# 支え方の絵。押す所と、長さ l、たわみ量 δ がどこなのかが分かるようにする
BEAM_SIZES = f"""
    <path d="M 20 34 L 132 34" {STRAIGHT}/>
    <path d="M 20 76 L 132 76 M 20 71 L 20 81 M 132 71 L 132 81" {SIZE}/><text x="76" y="92" {LETTER}>l</text>
"""
CENTER_FORCE = f"""
    <path d="M 76 2 L 76 28 M 71 23 L 76 29 L 81 23" {FORCE}/><text x="64" y="16" {LETTER}>F</text>
    <path d="M 76 36 L 76 53" {SIZE}/><text x="86" y="50" {LETTER}>δ</text>
"""
FIXED_FREE = draw_picture(f"""
    <rect x="8" y="12" width="12" height="46" {WALL}/>{BEAM_SIZES}
    <path d="M 20 34 Q 80 34 132 58" {BEAM}/>
    <path d="M 132 2 L 132 28 M 127 23 L 132 29 L 137 23" {FORCE}/><text x="120" y="16" {LETTER}>F</text>
    <path d="M 132 36 L 132 54" {SIZE}/><text x="142" y="50" {LETTER}>δ</text>
""", width=152, css_class="choice")
SUPPORTED_SUPPORTED = draw_picture(f"""
    <path d="M 20 36 L 11 54 L 29 54 Z" {WALL}/><circle cx="132" cy="45" r="9" {WALL}/>{BEAM_SIZES}
    <path d="M 20 34 Q 76 82 132 34" {BEAM}/>{CENTER_FORCE}
""", width=152, css_class="choice")
FIXED_FIXED = draw_picture(f"""
    <rect x="8" y="12" width="12" height="46" {WALL}/><rect x="132" y="12" width="12" height="46" {WALL}/>{BEAM_SIZES}
    <path d="M 20 34 C 46 34 50 58 76 58 C 102 58 106 34 132 34" {BEAM}/>{CENTER_FORCE}
""", width=152, css_class="choice")

# 見立ての絵。左は板バネ式のボタン、右は、それを1本の梁に見立てたもの
BUTTON_MODEL = draw_picture(f"""
    <path d="M 4 86 L 178 86" {SIZE}/><rect x="6" y="30" width="14" height="56" {WALL}/>
    <path d="M 20 46 L 128 46" {BEAM}/><text x="58" y="66" {WORD}>板バネ</text>
    <rect x="94" y="20" width="56" height="24" rx="3" {SECTION}/><text x="122" y="36" {WORD}>ボタン</text>
    <rect x="116" y="48" width="12" height="9" {SECTION}/>
    <rect x="98" y="68" width="48" height="18" fill="#f6e0d3" stroke="#c4510a" stroke-width="2"/><text x="122" y="81" font-size="10.5" text-anchor="middle">スイッチ</text>
    <path d="M 122 0 L 122 14 M 117 9 L 122 15 L 127 9" {FORCE}/>
    <path d="M 192 48 L 226 48 M 219 42 L 227 48 L 219 54" {SIZE}/><text x="209" y="38" {WORD}>見立てる</text>
    <rect x="246" y="14" width="14" height="56" {WALL}/><path d="M 260 40 L 390 40" {STRAIGHT}/>
    <path d="M 260 40 Q 330 40 390 66" {BEAM}/><path d="M 390 6 L 390 34 M 385 29 L 390 35 L 395 29" {FORCE}/><text x="378" y="20" {LETTER}>F</text>
    <text x="322" y="90" {WORD}>片方だけを固定した梁（片持ち梁）</text>
""", width=420, css_class="model")
