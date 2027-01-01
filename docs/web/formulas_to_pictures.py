r"""解説の Web ページの数式を、絵に直す

使い方：zensical でページを作った後に「python docs/web/formulas_to_pictures.py web_page/docs」を実行する。

zensical が作ったページには、数式が \(h^3\) のような文字のまま入っている。それを1つずつ、数式の形の絵に置き換える。
絵にするのは、ブラウザの翻訳で英語に直しても、数式が崩れず、文の途中の正しい場所に残るようにするため。
"""
import html            # 「&lt;」のような書き方を、元の「<」に戻すために使う
import pathlib         # フォルダの中のファイルを順に開くために使う
import re              # 数式の書いてある所を探すために使う
import sys             # 実行するときに書いたフォルダの名前を受け取る
import urllib.parse    # 絵を、ページの中に書ける文字に直すために使う
import ziamath         # 数式を絵に直すライブラリ

ziamath.config.precision = 2    # 線の位置を、小数点より下2桁までで書く（ページを軽くするため）
LETTER_SIZE = 20                # 絵を描くときの、文字の大きさ


def formula_to_picture(found):
    """ページの中の数式を1つ受け取り、絵に直して返す（found[1]：文の途中なら span、独立した式なら div、found[2]：数式）"""
    tag, formula = found[1], html.unescape(found[2])
    picture = ziamath.Latex(formula, size=LETTER_SIZE, inline=(tag == "span")).svg()    # SVG という、図形を文字で書く形式の絵
    left, top, width, height = [float(number) for number in re.search('viewBox="(.*?)"', picture)[1].split()]    # 絵の範囲（文字の下端が、上下の 0 になる）
    size = f"height: {height/LETTER_SIZE:.3f}em; vertical-align: {-(top + height)/LETTER_SIZE:.3f}em"            # まわりの文字に、大きさと、下端の位置を合わせる（em：文字の大きさの何倍か）
    address = urllib.parse.quote(picture.replace('"', "'"), safe=" '/:=(),;")
    return f'<{tag} class="arithmatex"><img src="data:image/svg+xml,{address}" style="{size}" alt="{html.escape(formula)}"></{tag}>'


for page_path in pathlib.Path(sys.argv[1]).rglob("*.html"):    # rglob：中のフォルダまで、全部探す
    page = page_path.read_text(encoding="utf-8")
    page = re.sub(r'<(span|div) class="arithmatex">\\[(\[](.*?)\\[)\]]</\1>', formula_to_picture, page, flags=re.DOTALL)    # 見つけた数式を、全部置き換える
    page_path.write_text(page, encoding="utf-8")
