# tawami（たわみ）

梁（はり）の曲げ応力、たわみ、安全率、疲労を計算する Python プログラムです。部品を単純な梁に置き換えて、壊れないかを式で確かめる、1DCAE（1D CAE）の道具として使えます。名前は、梁が曲がる量を表す「たわみ」から付けました。

**ブラウザですぐに使えます：<https://modelingdesign.github.io/tawami/>**

**English**: tawami calculates the bending stress, deflection, safety factors, and fatigue of beams. The [calculator](https://modelingdesign.github.io/tawami/?lang=en) runs in your browser and has an English screen. The [guide](https://modelingdesign.github.io/tawami/docs/) is written in Japanese, but your browser can translate it (right-click the page, and choose "Translate to English" in Chrome or Edge).

断面、支え方、応力、疲労の計算をする関数を選んで並べ、知りたい値を `unknown1` などと書いて指定すると、連立方程式を解いて答えを出します。寸法から安全率を求めることも、安全率から寸法を求めることもできます。壊れるかどうかの判定と、どこをどちらへ変えれば強くなるかも、一緒に出します。

特に、梁に見立てたボタンの強度設計を主眼に置いています。
計算の考え方、設計例、プログラムの中身は、**[解説](https://modelingdesign.github.io/tawami/docs/)** で説明しています（同じものを、[GitHub でも読めます](https://github.com/modelingdesign/tawami/blob/main/docs/README.md)）。

## 使い方

使い方は3つあります。どれも、同じ計算をします。

### Web ページで使う

<https://modelingdesign.github.io/tawami/> を開くと、下の画面が出ます。何も入れずに、PC でもスマートフォンでも使えます。初めて開いたときは、準備に20秒ほどかかることがあります。題名の横の「English」を押すと、英語の画面に替わります。

計算は、全部、開いた端末の中で行います。入れた数字が、外へ送られることはありません。

材料は名前で、断面と支え方は絵で選びます。分かっている値には数字を入れ、知りたい値には「求める」のチェックを付けると、壊れるかどうか、2つの安全率、壊れないようにする直し方が出ます。どの値を、どちらへ変えれば強くなるかと、その理由も、1つの式で分かります。値を変えると、結果もすぐに変わります。その下には、計算に使っている式と、グラフも出ます。

- **安全率を知りたいとき**：断面の寸法、長さ、たわみに数字を入れ、「押す力」と、2つの「安全率」にチェックを付けます（最初の状態）。力が決まっているときは、「押す力」の代わりに「たわみ」にチェックを付けます。
- **断面の高さや、梁の長さを知りたいとき**：「断面の高さ」か「梁の長さ」にも、チェックを付けます。安全率の目標を満たす値が求まります。安全率のチェックを外すと、好きな安全率を決めて求めることもできます。

結果の見方と、困ったときの直し方は、[操作画面の使い方](https://modelingdesign.github.io/tawami/docs/screen_guide.html) にあります。画面を使って寸法を決める手順は、設計例の [板バネ式ボタン](https://modelingdesign.github.io/tawami/docs/examples/button.html#2-操作画面で寸法を決める) と、[棚板](https://modelingdesign.github.io/tawami/docs/examples/shelf.html#2-操作画面で板厚を決める) で、順に説明しています。

<img src="https://raw.githubusercontent.com/modelingdesign/tawami/main/docs/figures/app_screen.png" width="800" alt="tawami の操作画面。左に、材料、断面、支え方と力、一発破壊、疲労破壊の入力欄が並び、右に、「壊れます」という判定、2つの安全率、直し方と、その理由の式が出ている。その下に、計算の式が、数字と答えを入れて並んでいる">

### 同じ画面を、自分の PC で開く

[Python](https://www.python.org/)（3.11以上）を入れてから、次のように打つと、必要なライブラリも一緒に入ります（Mac では、`pip` の代わりに `pip3` と打ちます）。

```
pip install tawami
```

次のように打つと、上と同じ画面がブラウザで開きます。終わるときは、打った所で Ctrl + C を押し、`(y/N)` と聞かれたら、y と Enter を押します。

```
tawami
```

`tawami` が見つからないと表示されるときは、代わりに `python -m tawami`（Mac では `python3 -m tawami`）と打ってください。新しい版に替えるときは、`pip install --upgrade tawami` と打ちます。

### プログラムを書いて使う

入れ方は、上と同じです。入れた後は、どのフォルダからでも、`from tawami import *` と書いて使えます。使用例は、[example.py](https://github.com/modelingdesign/tawami/blob/main/example.py) にまとめてあります。

自分の値で計算するときは、`solve_beam` の中に、断面、支え方、一発破壊、疲労破壊の関数を、次のように1行に1つずつ書きます。分かっている値には数値を、知りたい値には `unknown1`、`unknown2`、`unknown3` を書きます。

`unknown` は、1つの関数に1つまでです。全部の数は、並べた関数の数より1つ少なくします（下の例では、関数が4つなので、`unknown` は3つ）。

```python
from tawami import *

result = solve_beam(
    rectangle(w=5, h=0.7),                                 # 長方形断面
    fixed_free(E=2300, l=15, delta=2, F=unknown1),         # 片持ち梁
    bending_stress(sigma_B=45, S=unknown2),                # 一発破壊
    fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown3),   # 疲労破壊（片振り。a と b は、ABS樹脂の値）
)
plot_goodman(result).show()                                # 結果をグラフにして、ブラウザで開く
```

```
【答え】
        値 単位                    意味
F   0.5844  [N]                  押す力
S    2.096  [-]  一発破壊に対する安全率
S_f 0.8093  [-]  疲労破壊に対する安全率
============================================================

【判定】× 壊れます
約17万回くり返すと、疲労で壊れる計算です。100万回まで、もちません。
注意：たわみが、長さの1/10（1.5 [mm]）より大きいので、計算と実物の差が大きくなります。

【直し方】どれか1つを変えて、安全率の目標（S は 2 以上、S_f は 1.5 以上）を満たす値
      1割増やしたときの安全率   目標を満たす値              意味
l                     +21 [%]   20.5 [mm] 以上          梁の長さ
h                      -9 [%]  0.377 [mm] 以下        断面の高さ
w                  変わらない                -          断面の幅
delta                  -9 [%]   1.07 [mm] 以下  押した所のたわみ

【強くする向き】たわみが決まっているときは、ゆるやかに曲がる、長くて薄い梁ほど、壊れにくくなります。
安全率は、sigma_B * l^2 / (E * h * delta) に比例します。
「/」の前の値は、増やすと強くなり、後ろの値は、増やすと弱くなります。
```

`S_f` が1より小さいので、この寸法では、100万回押す前に疲労で壊れる計算になります。長さを20.5 [mm]以上にするか、高さを0.377 [mm]以下にすれば、目標を満たします。

安全率の目標を満たす寸法を、直接求めることもできます。例えば、`rectangle(w=5, h=unknown4)` のように、`unknown` を1つ多く書くと、2つの安全率が両方とも目標以上になる、ぎりぎりの高さが求まります。目標を変えるときは、`solve_beam` の最後に `target_S=3, target_S_f=1.5` のように書きます。寸法の決め方は、[ボタンの設計例](https://modelingdesign.github.io/tawami/docs/examples/button.html#2-操作画面で寸法を決める) にあります。

## グラフ

計算の結果を渡すと、グラフを返します。後ろに `.show()` を付けると、ブラウザで開きます。操作画面のグラフも、同じ関数で作っています。

| グラフ | 関数 | 分かること | 見方 |
| :-- | :-- | :-- | :-- |
| せん断力図と、曲げモーメント図 | `plot_beam_forces` | 力が、梁のどこで大きくなるか | [3.3節](https://modelingdesign.github.io/tawami/docs/theory/3_supports.html#33-せん断力図と曲げモーメント図) |
| 修正グッドマン線図 | `plot_goodman` | 梁の応力が、壊れない範囲に入っているか | [5.9節](https://modelingdesign.github.io/tawami/docs/theory/5_fatigue.html#59-グラフの見方) |
| S-N曲線 | `plot_sn_curve` | 繰り返し回数に対して、応力にどのくらい余裕があるか | [5.9節](https://modelingdesign.github.io/tawami/docs/theory/5_fatigue.html#59-グラフの見方) |
| 寸法を変えたときの安全率 | `plot_safety_factors` | どの寸法なら、安全率の目標を満たすか | [7.5節](https://modelingdesign.github.io/tawami/docs/theory/7_dimensions.html#75-プログラムで寸法を決める) |

## 関数と、解説の対応

関数は、断面、梁の支え方、一発破壊、疲労破壊の順に書きます。解説の章も、同じ順に並んでいます。

| 順番 | 決めること | 関数 | 解説 |
| :-: | :-- | :-- | :-- |
| 1 | 断面 | 基本の形：`rectangle`（長方形）、`hollow_rectangle`（中空長方形）、`circle`（円形）、`hollow_circle`（中空円形）、`ellipse`（楕円形）、`triangle`（三角形）、`trapezoid`（台形）<br>板を組み合わせた形：`t_shape`（T字形）、`inverted_u_shape`（逆U字形）、`inverted_l_shape`（逆L字形）、`i_shape`（I字形）、`h_shape`（H字形）、`c_shape`（コの字形） | [2章](https://modelingdesign.github.io/tawami/docs/theory/2_sections.html) |
| 2 | 梁の支え方 | 1か所を押す：`fixed_free`（片持ち梁）、`supported_supported`（両端単純支持梁）、`fixed_fixed`（両端固定梁）<br>全体に力をかける（等分布荷重）：`fixed_free_distributed`、`supported_supported_distributed`、`fixed_fixed_distributed` | [3章](https://modelingdesign.github.io/tawami/docs/theory/3_supports.html) |
| 3 | 応力（一発破壊） | `bending_stress`（曲げ応力と、一発破壊に対する安全率） | [4章](https://modelingdesign.github.io/tawami/docs/theory/4_strength.html) |
| 4 | 疲労（疲労破壊） | `fatigue_one_way`（片振り。押しボタンのように、片側だけに力をかけて離す場合）、`fatigue_two_way`（両振り。左右に倒すレバーのように、反対側にも同じ力をかける場合）。どちらも、疲労破壊に対する安全率と、壊れるまでの回数を求める | [5章](https://modelingdesign.github.io/tawami/docs/theory/5_fatigue.html) |

解説には、ほかに [1章 設計の考え方の概要](https://modelingdesign.github.io/tawami/docs/theory/1_overview.html)、[6章 材料の値](https://modelingdesign.github.io/tawami/docs/theory/6_materials.html)、[7章 寸法の決め方](https://modelingdesign.github.io/tawami/docs/theory/7_dimensions.html)、設計例（[板バネ式ボタン](https://modelingdesign.github.io/tawami/docs/examples/button.html)、[棚板](https://modelingdesign.github.io/tawami/docs/examples/shelf.html)）、[プログラムの解説](https://modelingdesign.github.io/tawami/docs/program/flow.html) があります。全部の一覧は、[解説の目次](https://modelingdesign.github.io/tawami/docs/) にあります。

計算結果は目安です。人のけがや事故につながる部品は、この計算だけで決めないでください。計算が使える梁の形は [解説の3.4節](https://modelingdesign.github.io/tawami/docs/theory/3_supports.html#34-梁の式が使える範囲) に、計算に入っていないことは [7.6節](https://modelingdesign.github.io/tawami/docs/theory/7_dimensions.html#76-計算した後に確かめること) にまとめてあります。

S-N曲線の係数 `a`、`b` は、材料や試験条件で変わり、片振り用と両振り用でも違います。代表的な材料の値と出典は、[解説の6.1節](https://modelingdesign.github.io/tawami/docs/theory/6_materials.html#61-代表的な材料のs-n曲線の係数) と [6.4節](https://modelingdesign.github.io/tawami/docs/theory/6_materials.html#64-弾性率と引張強さの目安) にあります。使う銘柄の試験データがあれば、その値を入れ、最後は試作品で確かめてください。

割れる前に、曲がったまま元に戻らなくなることもあります。これを防ぐための、安全率の目標の決め方は、[解説の4.5節](https://modelingdesign.github.io/tawami/docs/theory/4_strength.html#45-元に戻る限界と安全率の目標) にあります。

## 今後の予定

上から順に、1つずつ進めます。どの段階でも、`python -m pytest` が全部合格することを確かめます。

### 1〜6（完了）

1. ファイルを分ける
2. グラフを足す（Plotly）
3. 名前を `tawami` にそろえる
4. 操作画面を作る（marimo）。日本語と英語を切り替えられる
5. Web で公開する（GitHub Pages）。操作画面と解説が、main に取り込むたびに、自動で新しくなる
6. ライブラリとして公開する（[PyPI](https://pypi.org/project/tawami/)）。新しい版を公開する手順は、解説の [PyPI への公開](https://modelingdesign.github.io/tawami/docs/program/release.html) にある

## フォルダ構成

```
tawami/                 リポジトリ
├─ tawami/              計算とグラフと操作画面（ライブラリになる部分）。すぐ下にあるのは、計算とグラフのファイル
│  ├─ __init__.py       下のファイルの関数を集めて、「import tawami」だけで使えるようにする
│  ├─ __main__.py       「tawami」と打ったときに、操作画面を開く
│  ├─ variables.py      unknown1 などの変数と、結果の表に出す単位と意味
│  ├─ sections.py       断面
│  ├─ supports.py       梁の支え方
│  ├─ strength.py       応力（一発破壊）
│  ├─ fatigue.py        疲労破壊（片振りと両振り）
│  ├─ solver.py         連立方程式を解いて、結果を表にする
│  ├─ advice.py         判定（壊れるかどうか）、注意、直し方、強くする向き
│  ├─ trouble.py        計算できないときの、理由と、計算できる組み合わせ
│  ├─ report.py         計算して、答え、判定、直し方を表示する（solve_beam）
│  ├─ texts.py          数値を、読みやすい文字に直す
│  ├─ plots.py          グラフ
│  ├─ materials.py      材料の代表値
│  └─ screen/           操作画面のファイル
│     ├─ __init__.py    このフォルダの説明
│     ├─ app.py         画面の並べ方（この画面を開く）
│     ├─ formulas.py    画面に出す数式と、その説明
│     ├─ english.py     画面に出す文の、日本語と英語の対訳表
│     ├─ pictures.py    断面と支え方を選ぶボタンの絵
│     ├─ app.css        画面の見た目（文字の大きさ、色、並べ方）
│     └─ web_preparing.html    Web ページで、使えるようになるまでの間に出す案内
├─ example.py           使用例
├─ .github/workflows/   公開の手順（GitHub のコンピューターが実行する）
│  ├─ web_page.yml      操作画面と解説を、Web ページとして公開する
│  └─ pypi.yml          PyPI に公開する
├─ pyproject.toml       ライブラリとして配るための設定（名前、版の番号、一緒に入れるライブラリ）
├─ requirements.txt     プログラムを直すときに使うライブラリ
├─ zensical.toml        解説を Web ページに直す道具の設定
├─ tests/               計算結果が変わっていないか、英語の書き忘れが無いか、Web ページが動くかなどの確認
└─ docs/                解説（README.md が目次）
   ├─ screen_guide.md   操作画面の使い方
   ├─ theory/           計算の考え方（1_overview.md から、番号の順に読む）
   ├─ examples/         設計例（板バネ式ボタン、棚板）
   ├─ program/          プログラムの解説
   ├─ figures/          解説の図
   └─ web/              解説を Web ページに直すときに使うファイル
```

## In English

tawami is a Python library for checking whether a beam will break, and for finding its dimensions. Write the values you know, and write `unknown1`, `unknown2`, and so on for the values you want to find. tawami then solves the beam, stress, and fatigue equations together.

```python
from tawami import *

solve_beam(
    # section: width w [mm], height h [mm]
    rectangle(w=5, h=unknown1),
    # cantilever: elastic modulus E [MPa], length l [mm], deflection delta [mm], force F [N]
    fixed_free(E=2300, l=15, delta=2, F=unknown2),
    # single load: tensile strength sigma_B [MPa], safety factor S
    bending_stress(sigma_B=45, S=unknown3),
    # fatigue: S-N curve coefficients a and b, number of cycles N, safety factor S_f
    fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=1.5),
)
# h = 0.3777 [mm], F = 0.09177 [N], S = 3.886
```

`solve_beam` also prints whether the beam will break, how to fix it, and which direction makes it stronger. This printed text is in Japanese; the calculator screen shows the same information in English.

There are 13 section shapes, 3 kinds of supports with point or distributed loads, and one-way or two-way fatigue loading. Install it with `pip install tawami` (Python 3.11 or later). Then type `tawami` to open the calculator in your browser, and choose "English" at the top. The results are estimates: always confirm them with a prototype.
