"""書き出した Web ページをブラウザで開いて、本当に動くかを確かめる（公開する前に、.github/workflows/web_page.yml が実行する）

使い方：python tests/check_web_page.py ページのフォルダ
必要なライブラリがページに入っていないときなどは、書き出しは成功しても、ページが真っ白になる。それを、公開する前に見つける。
"""
import functools                    # フォルダを決めた、ページの送り役を作るために使う
import http.server                  # ページをブラウザに送る、簡単なサーバー
import pathlib                      # ページのファイルを開くために使う
import re                           # ページの中から、絵の場所を探すために使う
import sys                          # 実行するときに書いたフォルダの名前を受け取る
import threading                    # サーバーを、ブラウザの操作と同時に動かすために使う
import playwright.sync_api          # ブラウザを自動で操作するライブラリ

# 1. ページのフォルダを、http://localhost:8765/ で開けるようにする
page_sender = functools.partial(http.server.SimpleHTTPRequestHandler, directory=sys.argv[1])    # sys.argv[1]：実行するときに書いたフォルダ
server = http.server.ThreadingHTTPServer(("localhost", 8765), page_sender)
threading.Thread(target=server.serve_forever, daemon=True).start()                              # daemon=True：確かめ終わったら、サーバーも終わる



def check_page(browser):
    """ブラウザで開いて、数字を変える。英語の画面と、解説も開く。待っても思ったとおりにならないときは、エラーで止まる"""
    page = browser.new_page()
    page.goto("http://localhost:8765/")
    page.get_by_text("準備中です").wait_for()                                     # 準備中の案内が出るまで待つ
    page.get_by_text("準備中です").wait_for(state="hidden", timeout=180000)       # Python の準備ができて、案内が消えるまで待つ（長くて180秒）
    height_input = page.locator(".field", has_text="断面の高さ").locator("input")
    height_input.fill("0.47")                                                     # 最初の値の 0.9 より薄くすると、壊れなくなる（ボタンの設計例の2節）
    height_input.press("Enter")
    page.get_by_text("○ 壊れません").wait_for()
    # 計算が終わるのを待たずに、4つの欄を続けて変える（前に、先に打った数字が捨てられて、画面の数字と計算が食い違ったことがあった）
    for input_name, typed_text in [["断面の幅", "6"], ["断面の高さ", "0.7"], ["梁の長さ", "18"], ["押した所のたわみ", "0.9"]]:
        page.locator(".field", has_text=input_name).locator("input").fill(typed_text)
    page.locator(".answer", has_text="0.1826").wait_for()                         # 4つとも計算に入ると、押す力は 0.1826 [N] になる
    page.locator(".field", has_text="断面の幅").get_by_role("checkbox").click()   # 幅を求めようとすると、答えが無いので、理由と、計算できる組み合わせが出る
    page.get_by_role("heading", name="こうすると、計算できます").wait_for()
    page.goto("http://localhost:8765/?lang=en")                                   # 英語の画面
    page.get_by_text("Getting ready").wait_for(state="hidden", timeout=180000)
    page.get_by_text("✗ Will break").wait_for()
    page.goto("http://localhost:8765/docs/theory/2_sections.html")                # 解説
    page.get_by_role("heading", name="2. 断面", exact=True).wait_for()
    assert page.locator(".arithmatex img").count() > 100                          # 数式が、絵に直っているか
    assert "\\(" not in page.locator("article").inner_text()                      # \( で始まる数式が、文字のまま残っていないか


def check_reload(browser):
    """途中で通信が1回切れても、自動でページを開き直して、使えるようになるか"""
    failed_addresses = []                                                         # 失敗させた通信の、アドレス

    def fail_once(route):
        """1回目の通信だけを失敗させる（route：ブラウザが、ファイルを取りに行くところ）"""
        if failed_addresses == []:
            failed_addresses.append(route.request.url)
            route.abort()
        else:
            route.continue_()

    page = browser.new_page()
    page.route("**/plotly-*.whl", fail_once)                                      # グラフのライブラリを取りに行くたびに、fail_once を呼ぶ
    page.goto("http://localhost:8765/")
    page.get_by_text("× 壊れます").wait_for(timeout=180000)
    assert len(failed_addresses) == 1


def check_link_card(page_name):
    """リンクを貼ったときに出る題名と絵の印（docs/web/add_link_cards.py が足す）があるか。その絵のファイルも、ページのフォルダに入っているか"""
    page_folder = pathlib.Path(sys.argv[1])
    page_text = (page_folder/page_name).read_text(encoding="utf-8")
    assert '<meta property="og:title"' in page_text
    picture_name = re.search('"og:image" content="https://modelingdesign.github.io/tawami/(.*?)"', page_text)[1]
    assert (page_folder/picture_name).exists()


# 2. Chrome の元になっているブラウザ（Chromium）と、Firefox の両方で確かめる
with playwright.sync_api.sync_playwright() as browser_tools:
    for browser_tool in [browser_tools.chromium, browser_tools.firefox]:
        browser = browser_tool.launch()
        check_page(browser)
        check_reload(browser)
        browser.close()
        print(f"ページは、{browser_tool.name} で、正しく動きました")

# 3. リンクを貼ったときの表示を、操作画面と解説で確かめる
for page_name in ["index.html", "docs/index.html", "docs/examples/button.html"]:
    check_link_card(page_name)
