"""Web ページのリンクを X や LINE などに貼ったときに、題名、説明、絵が出るようにする

使い方：操作画面と解説のページを作った後に「python docs/web/add_link_cards.py web_page」を実行する。

X や LINE などは、リンクを貼られると、ページの最初の方にある <meta …> という印を読んで、題名、説明、絵を出す。その印を、全部のページに足す。
"""
import pathlib    # フォルダの中のページを順に開くために使う
import re         # ページの題名と説明を探すために使う
import sys        # 実行するときに書いたフォルダの名前を受け取る

PICTURE_ADDRESS = "https://modelingdesign.github.io/tawami/docs/figures/link_card.png"    # リンクと一緒に出す絵（https:// から書かないと、読んでもらえない）

page_folder = pathlib.Path(sys.argv[1])
for page_path in [page_folder/"index.html", *page_folder.glob("docs/**/*.html")]:    # 操作画面と、解説の全部のページ（**：中のフォルダまで探す）
    page = page_path.read_text(encoding="utf-8")
    title = re.search("<title>(.*?)</title>", page)[1]                               # ブラウザのタブに出る題名
    title = title.replace("tawami の解説 - tawami の解説", "tawami の解説")          # 解説の目次だけは、同じ言葉が2回並んでいるので、1回にする
    description = re.search('<meta name="description" content="(.*?)"', page)[1]     # 検索の結果に出る説明
    # 足す印（最後の行は、X で、絵を大きく出すための印）
    link_card = f"""<meta property="og:title" content="{title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:image" content="{PICTURE_ADDRESS}" />
    <meta name="twitter:card" content="summary_large_image" />
    """
    # どのページにもある viewport の印の前に入れる（一番前に入れると、文字の種類を表す charset の印が後ろにずれて、文字化けすることがある。1：最初の1か所だけ）
    page = page.replace('<meta name="viewport"', link_card + '<meta name="viewport"', 1)
    page_path.write_text(page, encoding="utf-8")
