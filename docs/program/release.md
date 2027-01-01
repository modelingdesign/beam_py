# PyPI への公開

PyPI（パイピーアイ）は、Python のライブラリの配布所です。ここに登録すると、だれでも `pip install tawami` と打つだけで、tawami を入れられるようになります。このページでは、作者が最初に1回だけ行う登録と、新しい版を公開する手順を説明します。

## 1. 最初に1回だけ行うこと

1. [PyPI](https://pypi.org/account/register/) で、アカウントを作ります。メールアドレスの確認と、2段階認証（スマートフォンの認証アプリなどを使う、2つ目の確認）の設定も、済ませてください。
2. ログインした状態で、[公開元を登録する画面](https://pypi.org/manage/account/publishing/)を開きます。
3. 「Add a new pending publisher」の「GitHub」に、次の5つを入れて、「Add」を押します（画面の言葉は、変わっていることがあります）。

表：公開元の登録に入れる文字

| 欄 | 入れる文字 |
| :-- | :-- |
| PyPI Project Name | `tawami` |
| Owner | `modelingdesign` |
| Repository name | `tawami` |
| Workflow name | `pypi.yml` |
| Environment name | `pypi` |

これは、「GitHub のこのリポジトリの、この手順から送られてきたものだけを、tawami として受け取る」という登録です（Trusted Publishing といいます）。パスワードの代わりになる文字（トークン）を GitHub に預けなくてよいので、漏れる心配がありません。表の最後の `pypi` は、GitHub の側で公開に使う「環境」の名前で、最初に公開したときに自動で作られます。

登録しただけでは、`tawami` という名前は、まだ予約されません。ほかの人が先に使うと、使えなくなってしまうので、続けて2節の公開まで進めてください。

## 2. 新しい版を公開する

1. [`pyproject.toml`](https://github.com/modelingdesign/tawami/blob/main/pyproject.toml) の `version` の番号を増やして、`main` に取り込みます。最初の公開では、`0.1.0` のままで大丈夫です。
2. GitHub の[新しい版を作る画面](https://github.com/modelingdesign/tawami/releases/new)を開き、タグ（版に付ける名前）を選ぶ欄に、`v0.1.0` のように、`v` と番号を続けて書きます。初めての番号なら、「Create new tag」を選びます。
3. 題名に番号を、説明に変わった所を書いて、「Publish release」を押します。
4. GitHub の[「Actions」の画面](https://github.com/modelingdesign/tawami/actions)で、「PyPI への公開」が動き始めます。数分で、緑の印になれば成功です。
5. [PyPI の tawami のページ](https://pypi.org/project/tawami/)を開いて、新しい番号が出ていることを確かめます。

同じ番号では、2回公開できません。公開した後に間違いに気づいたときは、番号を増やして、もう一度公開します。

表：版の番号の増やし方（例：0.1.0 の次）

| 変わった所 | 増やす数字 | 例 |
| :-- | :-- | :-- |
| 表示や説明の直し | 最後の数字 | 0.1.1 |
| 機能や材料の追加、計算結果が変わる直し | 真ん中の数字 | 0.2.0 |

## 3. 公開の前に、自動で確かめること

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

## 4. 最初の公開が終わったら

README と、[解説の目次の「使い方」](../README.md#使い方)には、GitHub から直接入れる方法を書いてあります。PyPI に出たことを確かめたら、`pip install tawami` に直します。

公開する前に `pip install tawami` と書いておかないのは、ほかの人が同じ名前で別のものを登録していたときに、それを入れさせてしまうおそれがあるためです。

---

[← Web ページの仕組み](web_page.md) ｜ [解説の目次](../README.md)
