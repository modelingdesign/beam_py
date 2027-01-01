# Web ページの仕組み

tawami の Web ページは2つある。1つは[操作画面](https://modelingdesign.github.io/tawami/)、もう1つは[この解説](https://modelingdesign.github.io/tawami/docs/)である。どちらも、GitHub Pages という、GitHub の無料のサービスで公開している。リポジトリの `main` に取り込むたびに、自動で新しくなる。

## 1. 操作画面：Python をブラウザの中で動かす

Python で作った画面を Web で公開するときは、ふつう、Python を動かし続けるコンピューター（サーバー）を用意する。tawami では、サーバーを使わない。ブラウザの中で動く Python（Pyodide という）を、ページと一緒に読み込んで、開いた人の端末の中で計算する。

- 良い所：入れた数字が外へ送られない。使う人が増えても、費用がかからない。
- 悪い所：初めて開いたときに、Python とライブラリを読み込むので、使えるようになるまでに10秒から20秒ほどかかる。

ページは、marimo の `marimo export html-wasm` という命令で書き出す。Python とライブラリもページの中に入れてあるので、ほかのサイトへの接続を止めている会社のネットワークでも使える。

## 2. 解説：文章を Web ページに直す

解説は、Markdown（マークダウン）という形式の文章で書いてある。GitHub でもそのまま読めるが、次の2つのために、Web ページにもしている。

- ブラウザの翻訳で、英語などに直して読めるようにする。GitHub のページには、中身が日本語でも「英語のページ」という印が付いているので、ブラウザの翻訳がうまく使えない。
- 全部の解説の目次を横に出して、言葉で検索できるようにする。

Web ページへの直し方は、2段階に分かれている。

1. `zensical`（ゼンシカル）という道具で、文章を、目次と検索の付いた Web ページに直す。設定は、[`zensical.toml`](https://github.com/modelingdesign/tawami/blob/main/zensical.toml) に書いてある。
2. [`formulas_to_pictures.py`](https://github.com/modelingdesign/tawami/blob/main/docs/web/formulas_to_pictures.py) で、ページの中の数式を、1つずつ絵に直す。数式を文字のまま置くと、翻訳したときに、文が数式の所で切れて、意味の通らない英語になる。絵にしておくと、文を1つのまとまりとして翻訳し、数式は元の形のまま、文の中に残る。

翻訳には、次の限界がある。

- プログラムと、図の中の文字は、日本語のまま残る。
- 1つの文に数式がいくつもあると、記号が文の終わりにずれることがある。

### 自分の PC で見る

文章を直したときは、次のようにページを作ると、公開する前に見た目を確かめられる。

```
pip install zensical==0.1.8 ziamath==0.13
zensical build
python docs/web/formulas_to_pictures.py web_page/docs
```

できた `web_page/docs/index.html` を、ブラウザで開く（検索だけは、公開したページでないと動かない）。

### 文章を書くときに気を付けること

GitHub と Web ページの両方で、同じように見えるように、次の形で書く。

- 新しいファイルを足したら、`zensical.toml` の `nav` と、[解説の目次](../README.md)にも足す。
- 箇条書きと表の前には、空の行を入れる。
- 箇条書きの中に入れる段落やプログラムは、半角の空白4つで字下げする。
- 解説どうしのリンクは、`../theory/2_sections.md` のように書く。プログラムへのリンクは、`https://github.com/…` から書く。

## 3. 自動で公開する

`main` に取り込むと、GitHub が用意したコンピューターが、[`web_page.yml`](https://github.com/modelingdesign/tawami/blob/main/.github/workflows/web_page.yml) に書いてある手順を、上から順に実行する（GitHub Actions という仕組み）。

表：公開の手順

| 順番 | すること |
| :-: | :-- |
| 1 | 必要なライブラリと、確かめるためのブラウザを入れる |
| 2 | テストをする |
| 3 | 操作画面を、ブラウザだけで動くページに書き出す |
| 4 | 早く使えるように、ファイルを小さくする |
| 5 | 使えるようになるまでの案内（`web_preparing.html`）を入れる |
| 6 | 解説を、Web ページに直す |
| 7 | 書き出したページをブラウザで開いて、操作画面と解説が正しく動くかを確かめる（`tests/check_web_page.py`） |
| 8 | 公開する |

途中のどこかで失敗すると、そこで止まり、公開中のページは前のまま残る。

失敗したときは、リポジトリの「Actions」の画面で、赤い印の付いた所を開くと、原因が出ている。8の「公開する」だけが失敗したときは、GitHub の側の一時的な不調のことがあるので、「Re-run failed jobs」を押して、そこだけをやり直す。

---

[← 材料、断面、文章の足し方](customize.md) ｜ [解説の目次](../README.md)
