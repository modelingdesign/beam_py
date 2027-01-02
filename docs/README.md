# tawami の解説

梁（はり）の曲げ応力、たわみ、安全率、疲労を計算する道具、tawami の解説です。計算の考え方、部品への当てはめ方、プログラムの中身を説明します。

**English**: This guide is written in Japanese, but your browser can translate it. Open the [web version of this guide](https://modelingdesign.github.io/tawami/docs/), right-click the page, and choose "Translate to English" in Chrome or Edge. The [calculator](https://modelingdesign.github.io/tawami/?lang=en) has an English screen.

## どこから読むか

| したいこと | 読む所 |
| :-- | :-- |
| まず計算してみたい | [操作画面の使い方](screen_guide.md) |
| 部品の寸法を決めたい | 似ている設計例（[ボタン](examples/button.md)、[棚板](examples/shelf.md)） |
| 式の意味や、計算が使える範囲を知りたい | 計算の考え方（[1章](theory/1_overview.md)から順に読む） |
| 材料の値と、その出典を知りたい | [6章](theory/6_materials.md) |
| プログラムを読んだり、直したりしたい | プログラムの解説（[計算の流れ](program/flow.md)から読む） |

## 目次

### 操作画面の使い方

[操作画面の使い方](screen_guide.md)では、使う順番、「求める」を付ける所、結果の見方、困ったときの直し方を説明します。式を知らなくても読めます。

### 計算の考え方

式の意味と導き方を、計算する順番に説明します。前の章で求めた値を、次の章で使います。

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

計算の考え方を、具体的な部品に当てはめます。どちらから読んでも大丈夫です。

| 例 | 特徴 |
| :-- | :-- |
| [板バネ式ボタン](examples/button.md) | たわませる量が決まっている梁。疲労破壊で寸法が決まる |
| [棚板](examples/shelf.md) | 荷重が決まっている梁。たわみ量で寸法が決まる |

### プログラムの解説

プログラムの中身と、直し方を説明します。

| 解説 | 書いてあること |
| :-- | :-- |
| [計算の流れ](program/flow.md) | 関数を並べてから、答えが出るまでに起きること |
| [連立方程式の解き方](program/solver.md) | 答えの探し方と、エラーが出たときの見直し方 |
| [判定と直し方の求め方](program/advice.md) | 壊れるかどうかと、どこをどちらへ変えれば強くなるかの調べ方 |
| [操作画面の仕組み](program/screen.md) | 数字を変えてから、判定と直し方が出るまで |
| [材料、断面、文章の足し方](program/customize.md) | 自分でプログラムを直すときの手順 |
| [Web ページの仕組み](program/web_page.md) | 操作画面と、この解説を公開する方法 |
| [PyPI への公開](program/release.md) | `pip install tawami` で入る版を、新しくする手順（作者向け） |

## 使い方

使い方は3つあります。どれも、同じ計算をします。

- **Web ページで使う**：<https://modelingdesign.github.io/tawami/> を開いてください。何も入れずに、PC でもスマートフォンでも使えます。画面の使い方は、[操作画面の使い方](screen_guide.md)にあります。
- **同じ画面を、自分の PC で開く**：下の準備をしてから、`tawami` と打ちます。終わるときは、打った所で Ctrl + C を押します。
- **プログラムを書いて使う**：下の準備をしてから、`from tawami import *` で始まるプログラムを書きます。書き方は、[1.4節](theory/1_overview.md#14-プログラムで計算してみる)と、[使用例](https://github.com/modelingdesign/tawami/blob/main/example.py)を見てください。

自分の PC で使うときは、次の準備をします。

1. [Python](https://www.python.org/)（3.11以上）を入れます。Windows では、入れるときの最初の画面で、「Add python.exe to PATH」にチェックを付けてください。
2. Windows なら「コマンド プロンプト」、Mac なら「ターミナル」を開いて、次のように打ちます（Mac では、`pip` の代わりに `pip3` と打ちます）。必要なライブラリも、一緒に入ります。

    ```
    pip install tawami
    ```

`tawami` と打っても見つからないと表示されるときは、代わりに `python -m tawami`（Mac では `python3 -m tawami`）と打ってください。

新しい版に替えるときは、`pip install --upgrade tawami` と打ちます。
