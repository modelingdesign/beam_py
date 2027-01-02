# 計算の流れ

`solve_beam` を使うと、寸法から安全率を求めることも、反対に、安全率から寸法を求めることもできます。ここでは、まず動かして結果を見てから、そのときプログラムの中で何が起きているのかを、順に説明します。Python の変数、関数、リスト、辞書が分かれば読めます。

計算に使う式の意味は、[計算の考え方](../theory/1_overview.md)で説明しています。

## 1. まず、動かしてみる

例として、ABS樹脂の板バネ（幅5 [mm]、高さ0.7 [mm]、長さ15 [mm]）を、2 [mm]たわませて、100万回押す場合を計算してみましょう。プログラムの入れ方は、[解説の目次の「使い方」](../README.md#使い方)を見てください。

```python
from tawami import *

result = solve_beam(
    # 断面：幅 w [mm]、高さ h [mm]
    rectangle(w=5, h=0.7),
    # 片持ち梁：弾性率 E [MPa]、長さ l [mm]、たわみ量 delta [mm]、押す力 F [N]
    fixed_free(E=2300, l=15, delta=2, F=unknown1),
    # 一発破壊：引張強さ sigma_B [MPa]、安全率 S
    bending_stress(sigma_B=45, S=unknown2),
    # 疲労破壊（片振り）：S-N曲線の係数 a と b、押す回数 N [回]、安全率 S_f
    fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=unknown3),
)
```

分かっている値には数値を、知りたい値には `unknown1` などを書いています。実行すると、最後に、次の答えが表示されます。

```
【答え】
        値 単位                    意味
F   0.5844  [N]                  押す力
S    2.096  [-]  一発破壊に対する安全率
S_f 0.8093  [-]  疲労破壊に対する安全率
```

この結果から、次のことが分かります。

- `F`：この板バネを2 [mm]たわませるには、0.58 [N]の力が要ります。
- `S`：発生する応力は、1回で壊れる応力の半分ほどです。1回押しただけでは壊れません。
- `S_f`：1より小さいので、100万回押す前に、疲労で壊れます。

答えの下には、判定と、直し方の表と、強くする向きも出ます。

```
【判定】× 壊れます
約17万回くり返すと、疲労で壊れる計算です。100万回まで、もちません。
```

直し方の表の読み方は、[判定と直し方の求め方](advice.md)で説明しています。

では、高さを何 [mm]にすれば、100万回押しても壊れないでしょうか。今度は、高さ `h` に `unknown1` を書き、疲労破壊に対する安全率 `S_f` に、目標の1.5を書きます。

```python
solve_beam(
    rectangle(w=5, h=unknown1),                        # 知りたいのは、高さ h
    fixed_free(E=2300, l=15, delta=2, F=unknown2),
    bending_stress(sigma_B=45, S=unknown3),
    fatigue_one_way(a=1.9, b=0.15, N=1e6, S_f=1.5),    # S_f は、目標の 1.5 に決める
)
```

```
【答え】
       値  単位                    意味
h  0.3777  [mm]              断面の高さ
F 0.09177   [N]                  押す力
S   3.886   [-]  一発破壊に対する安全率
```

高さを約0.38 [mm]まで薄くすれば、100万回押しても壊れない計算になりました。その代わり、押す力は0.09 [N]まで軽くなることも分かります。

ここで注目してほしいのは、**同じ関数を並べたまま、 `unknown` を書く場所を変えただけ**で、逆向きの計算ができたことです。なぜ、こんなことができるのでしょうか。

## 2. 順番に計算せず、式を並べて、まとめて解く

理由は、計算の進め方にあります。梁の計算を手で行うときは、断面二次モーメント、押す力、曲げモーメント、応力、安全率の順に、1つずつ値を求めます。しかし、プログラムをこの順番で書くと、寸法から安全率は求められても、安全率から寸法は求められません。高さを求める計算、長さを求める計算、というように、求めたい値ごとに、逆向きの計算を書くことになります。

そこで、このプログラムでは、計算の順番を決めません。断面や支え方の関数は、値を計算する代わりに、成り立つ式を並べて返します。集めた式は、最後に連立方程式としてまとめて解きます（下の図）。こうすると、どの値が分かっていて、どの値が分からなくても、同じ式のままで解けます。

<img src="../figures/program_flow.png" width="720" alt="断面、支え方、応力、疲労の関数が返した式を集めて、連立方程式として解き、結果の表を作る流れ">

図：計算の流れ。橙の文字は、関数と関数をつなぐ変数、青の文字は、知りたい値を表します。

表：`solve_beam` の中で行うこと

| 順番 | すること | 書いてある所 |
| :-: | :-- | :-- |
| 1 | 断面、支え方、応力、疲労の関数が、式を返す | [`sections.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/sections.py)、[`supports.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/supports.py)、[`strength.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/strength.py)、[`fatigue.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/fatigue.py) |
| 2 | 全部の関数の式を、1つのリストに集める | [`solver.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/solver.py) の `calculate_beam` |
| 3 | 連立方程式を解く | `solver.py` の `solve_equations` |
| 4 | 求めた数値で、結果の表を作る | `solver.py` の `calculate_beam` |
| 5 | 表と答えを表示する | [`report.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/report.py) の `show_result` |
| 6 | 判定、直し方、強くする向きを求めて、表示する | `report.py` の `show_advice` と、[`advice.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/advice.py) |

ここからは、1節の最初の計算を例にして、1から5までを、順番に見ていきましょう。6は、[判定と直し方の求め方](advice.md)で説明します。

## 3. 関数は、模式図、式、変数、関数自身の4つを返す

断面、支え方、応力、疲労の関数は、どれも同じ形をしています。長方形断面の関数は、次のように書いてあります（「…」は、省いた所を表します）。

```python
# tawami/sections.py
def rectangle(w, h):
    # …
    equations = [sympy.Eq(I, w*h**3/12),                       # 断面二次モーメント
                 sympy.Eq(Z, w*h**2/6)]                        # 断面係数
    variables = {"w": w, "h": h, "I": I, "Z": Z}
    return figure, equations, variables, rectangle
```

表：関数が返す4つの値

| 名前 | 中身 | 使い道 |
| :-- | :-- | :-- |
| `figure` | 文字で描いた模式図と、計算式 | 結果と一緒に表示する。計算には使わない |
| `equations` | 成り立つ式のリスト。`sympy.Eq(左辺, 右辺)` が「左辺 ＝ 右辺」を表す | 連立方程式として解く |
| `variables` | 変数の名前と、その値の辞書 | 結果の表に、この順番で並べる |
| `rectangle`（関数自身） | この関数の名前 | 値を1つだけ変えて、計算し直すときに使う（[判定と直し方の求め方の3節](advice.md#3-値を1つだけ変えて計算し直す)） |

`sympy`（シンパイ）は、数式を、文字の入ったまま扱えるライブラリです。 `w` と `h` には、`solve_beam` に書いた値が、そのまま入ります。数値を書けば数値が、`unknown1` を書けば、これから求める変数が入ります。どちらの場合も、関数の中の式は同じです。そのため、1つの関数で、寸法から安全率を求めることも、安全率から寸法を求めることもできます。

## 4. 関数と関数は、同じ変数でつながる

断面の関数の `I` と `Z` には、数値も `unknown` も書きませんでした。これらは [`variables.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/variables.py) に用意してある変数で、別の関数の式どうしをつなぐ役目をします。例えば、断面の関数は $I = wh^3/12$ という式を、支え方の関数は $F = 3EI\delta/l^3$ という式を返します。両方に同じ変数 `I` が入っているので、まとめて解くと、断面の寸法と押す力がつながります。

例の計算では、次の9本の式が集まります。

表：例の計算で集まる式と、求める変数（ $\sigma_B$ は引張強さ、 $\sigma$ は曲げ応力、 $\sigma_w$ は疲労強度で、単位はどれも[MPa]）

| 関数 | 集まる式 | 新しく出てくる、つなぐ変数 | 知りたい値 |
| :-- | :-- | :-- | :-- |
| `rectangle` | $I = 5\times 0.7^3/12$ 、 $Z = 5\times 0.7^2/6$ | `I`、`Z` | なし |
| `fixed_free` | $F = 3\times 2300I\times 2/15^3$ 、 $M = 15F$ | `M` | `F` |
| `bending_stress` | $\sigma = M/Z$ 、 $\sigma_B = 45$ 、 $S = \sigma_B/\sigma$ | `sigma`、`strength` | `S` |
| `fatigue_one_way` | $\sigma_w = 1.9\sigma_B/(10^6)^{0.15}$ 、 $1/S_f = \sigma/(2\sigma_w) + \sigma/(2\sigma_B)$ | `sigma_w` | `S_f` |
| 合計 | 9本 | 6個 | 3個 |

`strength` は、引張強さを表す変数です。引張強さは、応力の関数だけに書けば済むように、この変数を通して、疲労の関数でも使っています。

連立方程式は、式の数と、求める変数の数が同じでないと、答えが1つに決まりません。例の計算では、式が9本あり、つなぐ変数が6個なので、知りたい値は、残りの3個になります。「`unknown` の数は、並べる関数の数より1つ少なくする」という決まりは、ここから来ています。

断面をT字形に替えると、断面の関数が返す式は5本に増えますが、つなぐ変数も5個（`h_w`、`A`、`e`、`I`、`Z`）に増えます。数の差は変わらないので、`unknown` の数も変わりません。

## 5. 式を集めて解く

`solve_beam` に並べた関数の返した値は、`calculate_beam` に渡されます。`calculate_beam` は、関数ごとに分かれている式と変数を、1つずつにまとめてから、`solve_equations` で解きます。

```python
# tawami/solver.py
equations = []                                               # 全部の式を入れるリスト
variables = {}                                               # 全部の変数を入れる辞書
# …
for figure, part_equations, part_variables, part_function in parts:    # 関数1つ分ずつ取り出す（模式図の figure は、計算には使わない）
    equations.extend(part_equations)                         # 式を後ろに足す
    variables.update(part_variables)                         # 変数を後ろに足す
# …
solved = solve_equations(equations)
```

`parts` には、`solve_beam` に並べた関数の数だけ、「模式図、式、変数、関数自身」の組が入っています。いくつ並べても同じ書き方で集められるので、疲労を計算しないときは、疲労の関数を並べなければ大丈夫です。

0以下の値や、断面の形にならない寸法（断面より大きい穴など）が書いてあれば、解く前に、直し方を書いて止まります（`check_positive` と `check_sizes`）。

`solve_equations` が答えを探す方法は、[連立方程式の解き方](solver.md)で説明します。

## 6. 結果の表を作る

`variables` には、変数の名前と、その値が入っています。この時点の値は、数値（`w` の 5 など）、知りたい値（`F` に書いた `unknown1` など）、つなぐ変数（`I` など）が混ざっています。そこで、求めた答えを当てはめて、全部を数値に直します。

```python
# tawami/solver.py
for variable_name, value in variables.items():               # 変数名と値を1組ずつ取り出す
    number = float(sympy.sympify(value).subs(solved))        # unknown1 や I を、求めた数値に置き換える（sympify：SymPy の数に直す）
    table.loc[variable_name] = [number] + VARIABLE_INFO[variable_name]   # [値, 単位, 意味] の1行を、表に足す
```

単位と意味は、`variables.py` の `VARIABLE_INFO` という辞書に書いてあります。例の計算の表は、次のようになります。

```
            値    単位                    意味
w            5    [mm]                断面の幅
h          0.7    [mm]              断面の高さ
I       0.1429  [mm^4]      断面二次モーメント
Z       0.4083  [mm^3]                断面係数
E         2300   [MPa]                  弾性率
l           15    [mm]                梁の長さ
delta        2    [mm]        押した所のたわみ
F       0.5844     [N]                  押す力
M        8.766  [N*mm]  曲げモーメントの最大値
sigma    21.47   [MPa]        曲げ応力の最大値
sigma_B     45   [MPa]                引張強さ
S        2.096     [-]  一発破壊に対する安全率
a          1.9     [-]           S-N曲線の係数
b         0.15     [-]           S-N曲線の指数
N        1e+06    [回]            繰り返し回数
sigma_a  10.73   [MPa]                応力振幅
sigma_m  10.73   [MPa]                平均応力
sigma_w  10.76   [MPa]        両振りの疲労強度
sigma_N  17.37   [MPa]        N 回で壊れる応力
S_f     0.8093     [-]  疲労破壊に対する安全率
```

表には、途中の値も含めて、全部の変数が入っています。値を1つだけ取り出すときは、`result.loc["F", "値"]` のように、変数の名前と「値」を書きます（`result` は、`solve_beam` が返した表）。

## 7. 表示とグラフは、計算と分ける

`solve_beam` は、模式図の表示、計算（`calculate_beam`）、結果の表示（`show_result`）、判定と直し方の表示（`show_advice`）を続けて行う関数です。直し方を求めるために、中で10回以上計算するので、0.5秒ほどかかります。少しずつ寸法を変えながら何度も計算するときや、操作画面のように、結果を別の形で見せるときは、計算だけをする `calculate_beam` を使います。

グラフの関数は [`plots.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/plots.py) にあります。どの関数も、結果の表を受け取ってグラフを返します。表に全部の値が入っているので、連立方程式を解き直さずに描けます。

表：グラフの関数に渡すもの

| 関数 | 渡すもの |
| :-- | :-- |
| `plot_goodman`、`plot_sn_curve` | 結果の表 |
| `plot_beam_forces` | 結果の表と、支え方の関数 |
| `plot_safety_factors` | 寸法を少しずつ変えて計算した、いくつもの表のリスト |

## 8. プログラムを読む順番

プログラムを読んでみたい方は、次の順番がおすすめです。どのファイルも、ほとんどの行に短い説明が付いています。

| 順番 | ファイル | 見る所 |
| :-: | :-- | :-- |
| 1 | [`example.py`](https://github.com/modelingdesign/tawami/blob/main/example.py) | 関数の並べ方と、グラフの出し方 |
| 2 | [`tawami/sections.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/sections.py) | `rectangle`。ほかの関数も、同じ形をしている |
| 3 | [`tawami/variables.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/variables.py) | つなぐ変数と、変数の単位と意味 |
| 4 | [`tawami/solver.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/solver.py) | 式を集めて解き、表にする所 |
| 5 | [`tawami/advice.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/advice.py) | 判定と直し方（[判定と直し方の求め方](advice.md)） |
| 6 | [`tawami/report.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/report.py) | `solve_beam` と、結果の表示 |
| 7 | [`tawami/screen/app.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/app.py) | 操作画面（[操作画面の仕組み](screen.md)） |

---

[解説の目次](../README.md) ｜ [連立方程式の解き方 →](solver.md)
