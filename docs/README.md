# tawami の解説

梁（はり）の曲げ応力、たわみ、安全率、疲労を計算する道具、tawami の解説である。計算の考え方、部品への当てはめ方、プログラムの中身を説明する。

**English**: This guide is written in Japanese, but your browser can translate it. Open the [web version of this guide](https://modelingdesign.github.io/tawami/docs/), right-click the page, and choose "Translate to English" in Chrome or Edge. The [calculator](https://modelingdesign.github.io/tawami/?lang=en) has an English screen.

## どこから読むか

| したいこと | 読む所 |
| :-- | :-- |
| まず計算してみたい | 下の「[使い方](#使い方)」と、[1章](theory/1_overview.md) |
| 部品の寸法を決めたい | 似ている設計例（[ボタン](examples/button.md)、[棚板](examples/shelf.md)） |
| 式の意味や、計算が使える範囲を知りたい | 計算の考え方（1章から順に読む） |
| 材料の値と、その出典を知りたい | [6章](theory/6_materials.md) |
| プログラムを読んだり、直したりしたい | プログラムの解説（[計算の流れ](program/flow.md)から読む） |

## 目次

### 計算の考え方

式の意味と導き方を、計算する順番に説明する。前の章で求めた値を、次の章で使う。

| 章 | 書いてあること |
| :-- | :-- |
| [1. 設計の考え方の概要](theory/1_overview.md) | 2種類の壊れ方、安全率、最初の計算例 |
| [2. 断面](theory/2_sections.md) | 曲がりにくさと、応力の出にくさを表す値。13種類の断面の式 |
| [3. 梁の支え方](theory/3_supports.md) | 押す力、たわみ量、曲げモーメントの関係。梁の式が使える範囲 |
| [4. 一発破壊](theory/4_strength.md) | 曲げ応力と安全率。元に戻らなくなる限界 |
| [5. 疲労破壊](theory/5_fatigue.md) | 繰り返しの力で壊れる応力と、壊れるまでの回数 |
| [6. 材料の値](theory/6_materials.md) | 材料ごとの値と、その出典 |
| [7. 寸法の決め方](theory/7_dimensions.md) | 安全率の目標から、寸法を決める手順 |

### 設計例

計算の考え方を、具体的な部品に当てはめる。どちらから読んでもよい。

| 例 | 特徴 |
| :-- | :-- |
| [板バネ式ボタン](examples/button.md) | たわませる量が決まっている梁。疲労破壊で寸法が決まる |
| [棚板](examples/shelf.md) | 荷重が決まっている梁。たわみ量で寸法が決まる |

### プログラムの解説

プログラムの中身と、直し方を説明する。

| 解説 | 書いてあること |
| :-- | :-- |
| [計算の流れ](program/flow.md) | 関数を並べてから、答えが出るまでに起きること |
| [連立方程式の解き方](program/solver.md) | 答えの探し方と、エラーが出たときの見直し方 |
| [操作画面の仕組み](program/screen.md) | 数字を変えてから、判定と直し方が出るまで |
| [材料、断面、文章の足し方](program/customize.md) | 自分でプログラムを直すときの手順 |
| [Web ページの仕組み](program/web_page.md) | 操作画面と、この解説を公開する方法 |

## 使い方

使い方は3つある。どれも、同じ計算をする。

- **Web ページで使う**：<https://modelingdesign.github.io/tawami/> を開く。何も入れずに、PC でもスマートフォンでも使える。
- **同じ画面を、自分の PC で開く**：下の準備をしてから、`python -m marimo run tawami/screen/app.py` と打つ。終わるときは、打った所で Ctrl + C を押す。
- **プログラムを書いて使う**：下の準備をしてから、`python example.py` と打つと、使用例の計算結果とグラフが出る。`example.py` をまねて、自分の値で計算する。

自分の PC で使うときは、次の準備をする。

1. [Python](https://www.python.org/)（3.11以上）を入れる。
2. [GitHub のページ](https://github.com/modelingdesign/tawami)の「Code」を押し、「Download ZIP」を選んで、プログラムを取り出す。
3. 取り出したフォルダ（`example.py` のある所）で `pip install -r requirements.txt` と打ち、必要なライブラリを入れる。
