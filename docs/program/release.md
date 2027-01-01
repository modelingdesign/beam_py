# PyPI への公開

PyPI（パイピーアイ）は、Python のライブラリの配布所です。tawami は2027年1月に登録したので、だれでも `pip install tawami` と打つだけで入れられます。このページでは、新しい版を公開する手順を、作者向けに説明します。

## 1. 新しい版を公開する

1. [`pyproject.toml`](https://github.com/modelingdesign/tawami/blob/main/pyproject.toml) の `version` の番号を、下の表のとおりに増やして、`main` に取り込みます。
2. GitHub の[新しい版を作る画面](https://github.com/modelingdesign/tawami/releases/new)を開き、タグ（版に付ける名前）を選ぶ欄に、`v0.2.0` のように、`v` と番号を続けて書いて、「Create new tag」を選びます。
3. 題名に番号を、説明に変わった所を書いて、「Publish release」を押します。
4. GitHub の[「Actions」の画面](https://github.com/modelingdesign/tawami/actions)で、「PyPI への公開」が動き始めます。数分で、緑の印になれば成功です。
5. [PyPI の tawami のページ](https://pypi.org/project/tawami/)を開いて、新しい番号が出ていることを確かめます。

表：版の番号の増やし方（例：0.1.0 の次）

| 変わった所 | 増やす数字 | 例 |
| :-- | :-- | :-- |
| 表示や説明の直し | 最後の数字 | 0.1.1 |
| 機能や材料の追加、計算結果が変わる直し | 真ん中の数字 | 0.2.0 |

同じ番号では、2回公開できません。公開した後に間違いに気づいたときは、番号を増やして、もう一度公開します。

PyPI のページに出る説明は、その版を公開したときの README です。README を直しても、新しい版を公開するまでは、前の説明のまま変わりません。

## 2. 公開の前に、自動で確かめること

「Publish release」を押すと、GitHub が用意したコンピューターが、[`pypi.yml`](https://github.com/modelingdesign/tawami/blob/main/.github/workflows/pypi.yml) に書いてある手順を、上から順に実行します。

表：公開の手順

| 順番 | すること |
| :-: | :-- |
| 1 | GitHub に書いた番号が、`pyproject.toml` の番号と同じかを確かめる |
| 2 | テストをする |
| 3 | 配布するファイルを作り、形や情報（名前や版など）に間違いが無いかを調べる |
| 4 | まっさらな環境に入れて、計算ができるかと、`tawami` と打って操作画面が開くかを確かめる |
| 5 | PyPI に公開する |

途中のどこかで失敗すると、そこで止まり、PyPI には何も出ません。「Actions」の画面で、赤い印の付いた所を開くと、原因が出ています。

公開せずに1から4までを試したいときは、「Actions」の画面で「PyPI への公開」を選び、「Run workflow」を押します（番号を比べる1は、飛ばされます）。

## 3. 公開元の登録（済んでいます）

PyPI には、tawami の公開元として、次の5つを登録してあります。

表：登録してある公開元

| 欄 | 登録した文字 |
| :-- | :-- |
| PyPI Project Name | `tawami` |
| Owner | `modelingdesign` |
| Repository name | `tawami` |
| Workflow name | `pypi.yml` |
| Environment name | `pypi` |

これは、「GitHub のこのリポジトリの、この手順から送られてきたものだけを、tawami として受け取る」という登録です（Trusted Publishing といいます）。パスワードの代わりになる文字（トークン）を GitHub に預けなくてよいので、漏れる心配がありません。

リポジトリや `pypi.yml` の名前を変えると、この登録と合わなくなって、公開できなくなります。変えるときは、[PyPI の公開元の画面](https://pypi.org/manage/project/tawami/settings/publishing/)の登録も、一緒に直してください。

別のライブラリを新しく登録するときは、[公開元を登録する画面](https://pypi.org/manage/account/publishing/)の「Add a new pending publisher」に、同じように5つを入れます。登録しただけでは、名前は予約されません。ほかの人に先に使われないように、続けて最初の版を公開してください。

---

[← Web ページの仕組み](web_page.md) ｜ [解説の目次](../README.md)
