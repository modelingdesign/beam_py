# tawami（たわみ）

梁（はり）の曲げ応力、たわみ、安全率、疲労を計算する Python プログラムです。部品を単純な梁に置き換えて、壊れないかを式で確かめる、1DCAE（1D CAE）の道具として使えます。名前は、梁が曲がる量を表す「たわみ」から付けました。

**ブラウザですぐに使えます：<https://modelingdesign.github.io/tawami/>**

**English**: tawami calculates the bending stress, deflection, safety factors, and fatigue of beams. The [calculator](https://modelingdesign.github.io/tawami/?lang=en) runs in your browser and has an English screen. The [guide](https://modelingdesign.github.io/tawami/docs/) is written in Japanese, but your browser can translate it (right-click the page, and choose "Translate to English" in Chrome or Edge).

断面、支え方、応力、疲労の計算をする関数を選んで並べ、知りたい値を `unknown1` などと書いて指定すると、連立方程式を解いて答えを出します。寸法から安全率を求めることも、安全率から寸法を求めることもできます。

特に、梁に見立てたボタンの強度設計を主眼に置いています。
計算の考え方、設計例、プログラムの中身は、**[解説](https://modelingdesign.github.io/tawami/docs/)** で説明しています（同じものを、[GitHub でも読めます](docs/README.md)）。

## 使い方

使い方は3つあります。どれも、同じ計算をします。

### Web ページで使う

<https://modelingdesign.github.io/tawami/> を開くと、下の画面が出ます。何も入れずに、PC でもスマートフォンでも使えます。初めて開いたときは、準備に20秒ほどかかることがあります。題名の横の「English」を押すと、英語の画面に替わります。

計算は、全部、開いた端末の中で行います。入れた数字が、外へ送られることはありません。

材料は名前で、断面と支え方は絵で選びます。分かっている値には数字を入れ、知りたい値には「求める」のチェックを付けると、計算の式と答え、壊れるかどうか、壊れないようにする直し方が出ます。値を変えると、結果とグラフもすぐに変わります。

- **安全率を知りたいとき**：断面の寸法、長さ、たわみに数字を入れ、「押す力」だけにチェックを付けます（最初の状態）。力が決まっているときは、「押す力」の代わりに「たわみ」にチェックを付けます。
- **断面の高さや、梁の長さを知りたいとき**：「断面の高さ」か「梁の長さ」にも、チェックを付けます。安全率の目標を満たす値が求まります。

具体的な使い方は、設計例の [板バネ式ボタン](docs/examples/button.md#7-プログラムと操作画面で求める) と、[棚板](docs/examples/shelf.md#6-プログラムと操作画面で求める) にあります。

<img src="docs/figures/app_screen.png" width="720" alt="tawami の操作画面。一番上に、使い方と、計算に入っていないことの注意がある。断面、支え方と力、一発破壊、疲労破壊のそれぞれに、入力欄と「求める」のチェック、計算の式と答えがあり、その下に「壊れます」という判定と、直し方が出ている">

### 同じ画面を、自分の PC で開く

最初に、必要なライブラリを入れます。

```
pip install -r requirements.txt
```

このリポジトリの一番上のフォルダ（`example.py` のある所）で次のように打つと、上と同じ画面がブラウザで開きます。終わるときは、打った所で Ctrl + C を押し、`(y/N)` と聞かれたら、y と Enter を押します。

```
python -m marimo run tawami/screen/app.py
```

### プログラムを書いて使う

ライブラリの入れ方は、上と同じです。`example.py` を実行すると、使用例の計算結果が表示され、グラフがブラウザで開きます。

```
python example.py
```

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
```

`S_f` が1より小さいので、この寸法では、100万回押す前に疲労で壊れる計算になります。寸法の見直し方は、[ボタンの設計例の4節](docs/examples/button.md#4-100万回押しても壊れない形状の設計例) にあります。

## グラフ

計算の結果を渡すと、グラフを返します。後ろに `.show()` を付けると、ブラウザで開きます。操作画面のグラフも、同じ関数で作っています。

| グラフ | 関数 | わかること | 見方 |
| :-- | :-- | :-- | :-- |
| せん断力図と、曲げモーメント図 | `plot_beam_forces` | 力が、梁のどこで大きくなるか | [3.3節](docs/theory/3_supports.md#33-せん断力図と曲げモーメント図) |
| 修正グッドマン線図 | `plot_goodman` | 梁の応力が、壊れない範囲に入っているか | [5.9節](docs/theory/5_fatigue.md#59-グラフの見方) |
| S-N曲線 | `plot_sn_curve` | 繰り返し回数に対して、応力にどのくらい余裕があるか | [5.9節](docs/theory/5_fatigue.md#59-グラフの見方) |
| 寸法を変えたときの安全率 | `plot_safety_factors` | どの寸法なら、安全率の目標を満たすか | [7.5節](docs/theory/7_dimensions.md#75-プログラムで寸法を決める) |

## 関数と、解説の対応

関数は、断面、梁の支え方、一発破壊、疲労破壊の順に書きます。解説の章も、同じ順に並んでいます。

| 順番 | 決めること | 関数 | 解説 |
| :-: | :-- | :-- | :-- |
| 1 | 断面 | 基本の形：`rectangle`（長方形）、`hollow_rectangle`（中空長方形）、`circle`（円形）、`hollow_circle`（中空円形）、`ellipse`（楕円形）、`triangle`（三角形）、`trapezoid`（台形）<br>板を組み合わせた形：`t_shape`（T字形）、`inverted_u_shape`（逆U字形）、`inverted_l_shape`（逆L字形）、`i_shape`（I字形）、`h_shape`（H字形）、`c_shape`（コの字形） | [2章](docs/theory/2_sections.md) |
| 2 | 梁の支え方 | 1か所を押す：`fixed_free`（片持ち梁）、`supported_supported`（両端単純支持梁）、`fixed_fixed`（両端固定梁）<br>全体に力をかける（等分布荷重）：`fixed_free_distributed`、`supported_supported_distributed`、`fixed_fixed_distributed` | [3章](docs/theory/3_supports.md) |
| 3 | 応力（一発破壊） | `bending_stress`（曲げ応力と、一発破壊に対する安全率） | [4章](docs/theory/4_strength.md) |
| 4 | 疲労（疲労破壊） | `fatigue_one_way`（片振り。押しボタンのように、片側だけに力をかけて離す場合）、`fatigue_two_way`（両振り。左右に倒すレバーのように、反対側にも同じ力をかける場合）。どちらも、疲労破壊に対する安全率と、壊れるまでの回数を求める | [5章](docs/theory/5_fatigue.md) |

解説には、ほかに [1章 設計の考え方の概要](docs/theory/1_overview.md)、[6章 材料の値](docs/theory/6_materials.md)、[7章 寸法の決め方](docs/theory/7_dimensions.md)、設計例（[板バネ式ボタン](docs/examples/button.md)、[棚板](docs/examples/shelf.md)）、[プログラムの解説](docs/program/flow.md) があります。全部の一覧は、[解説の目次](docs/README.md) にあります。

計算結果は目安です。人のけがや事故につながる部品は、この計算だけで決めないでください。計算が使える梁の形は [解説の3.4節](docs/theory/3_supports.md#34-梁の式が使える範囲) に、計算に入っていないことは [7.6節](docs/theory/7_dimensions.md#76-計算した後に確かめること) にまとめてあります。

S-N曲線の係数 `a`、`b` は、材料や試験条件で変わり、片振り用と両振り用でも違います。代表的な材料の値と出典は、[解説の6.1節](docs/theory/6_materials.md#61-代表的な材料のs-n曲線の係数) と [6.4節](docs/theory/6_materials.md#64-弾性率と引張強さの目安) にあります。使う銘柄の試験データがあれば、その値を入れ、最後は試作品で確かめてください。

割れる前に、曲がったまま元に戻らなくなることもあります。これを防ぐための、安全率の目標の決め方は、[解説の4.5節](docs/theory/4_strength.md#45-元に戻る限界と安全率の目標) にあります。

## 今後の予定

上から順に、1つずつ進めます。どの段階でも、`python -m pytest` が全部合格することを確かめます。

### 1〜5（完了）

1. ファイルを分ける
2. グラフを足す（Plotly）
3. 名前を `tawami` にそろえる
4. 操作画面を作る（marimo）。日本語と英語を切り替えられる
5. Web で公開する（GitHub Pages）。操作画面と解説が、main に取り込むたびに、自動で新しくなる

### 6. ライブラリとして公開する（PyPI）

- `pip install tawami` で入れられるようにする。入れた後に `tawami` と打つと、操作画面が開くようにする。
- 版の番号は `0.1.0` から始める。

### フォルダ構成（6まで終わったときの形）

```
tawami/                 リポジトリ
├─ tawami/              計算とグラフと操作画面（ライブラリになる部分）。すぐ下にあるのは、計算とグラフのファイル
│  ├─ __init__.py       下のファイルの関数を集めて、「import tawami」だけで使えるようにする
│  ├─ variables.py      unknown1 などの変数と、結果の表に出す単位と意味
│  ├─ sections.py       断面
│  ├─ supports.py       梁の支え方
│  ├─ strength.py       応力（一発破壊）
│  ├─ fatigue.py        疲労破壊（片振りと両振り）
│  ├─ solver.py         連立方程式を解く
│  ├─ plots.py          グラフ
│  ├─ materials.py      材料の代表値
│  └─ screen/           操作画面のファイル
│     ├─ __init__.py    このフォルダの説明
│     ├─ app.py         画面の並べ方（この画面を開く）
│     ├─ formulas.py    画面に出す数式と、その説明
│     ├─ advice.py      答えの求め方、判定（壊れるかどうか）、直し方
│     ├─ english.py     画面に出す文の、日本語と英語の対訳表
│     ├─ pictures.py    断面と支え方を選ぶボタンの絵
│     ├─ app.css        画面の見た目（文字の大きさ、色、並べ方）
│     └─ web_preparing.html    Web ページで、使えるようになるまでの間に出す案内
├─ example.py           使用例
├─ .github/workflows/web_page.yml    Web ページを公開する手順（GitHub のコンピューターが実行する）
├─ pyproject.toml       ライブラリの名前や版（6で作る）
├─ zensical.toml        解説を Web ページに直す道具の設定
├─ tests/               計算結果が変わっていないか、英語の書き忘れが無いか、Web ページが動くかの確認
└─ docs/                解説（README.md が目次）
   ├─ theory/           計算の考え方（1_overview.md から、番号の順に読む）
   ├─ examples/         設計例（板バネ式ボタン、棚板）
   ├─ program/          プログラムの解説
   ├─ figures/          解説の図
   └─ web/              解説を Web ページに直すときに使うファイル
```
