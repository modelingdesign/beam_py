# 操作画面の仕組み

[操作画面](https://modelingdesign.github.io/tawami/)で数字を変えると、すぐに判定と直し方が変わります。その間に、プログラムの中で起きていることを説明します。画面を開いて、数字を変えながら読むと、分かりやすいと思います。画面のファイルは、[`tawami/screen/`](https://github.com/modelingdesign/tawami/tree/main/tawami/screen) にまとめてあります。画面のファイルには計算式を書かず、計算は[計算の流れ](flow.md)で、判定と直し方は[判定と直し方の求め方](advice.md)で説明した関数に、どれも任せています。

## 1. marimo：値を変えると、関係する所だけが動き直す

ふつうのプログラムは、上から下へ1回だけ動きます。画面のプログラムでは、欄の数字が変わるたびに、計算と表示をやり直さなければなりません。操作画面は、これを自動で行う、marimo（マリモ）というライブラリで作ってあります。

marimo では、プログラムを「セル」という、小さなまとまりに分けて書きます。欄の値が変わると、その値を使っているセルだけが、順番どおりに、もう一度動きます。例えば、次の2つのセルを書くと、つまみを動かすたびに、断面二次モーメントの表示が変わる画面になります。

```python
@app.cell
def _():
    height_slider = marimo.ui.slider(0.5, 3, step=0.1, label="断面の高さ [mm]")
    height_slider                      # セルの最後に書いた値が、画面に出る
    return (height_slider,)            # ほかのセルに渡す変数


@app.cell
def _(height_slider):                  # ほかのセルから受け取る変数。つまみを動かすと、このセルが動き直す
    marimo.md(f"断面二次モーメントは {5*height_slider.value**3/12:.3f} [mm⁴]")
    return
```

どのセルがどの値を使っているかは、関数の引数と `return` から、marimo が自動で調べます。

## 2. 数字を変えてから、判定と直し方が出るまで

画面に出すものは、[`app.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/app.py) に書いてあります。主なセルには、名前を付けました。数字を変えると、次の順番で動きます。

表：数字を変えたときに動くセル

| 順番 | セルの名前 | すること | 使う関数 |
| :-: | :-- | :-- | :-- |
| 1 | `calculation` | 欄の文字を数値に直し、知りたい値と、2つの安全率を計算する | `read_number`、`advice.py` の `calculate_for_targets` |
| 2 | `input_cards` | 入力欄を並べる。「求める」を付けた値には、欄の代わりに答えを出す | `show_fields`、`show_card` |
| 3 | `judgment` | 壊れるかどうかの判定を出す | `advice.py` の `judge_beam` |
| 4 | `answers` | 安全率の棒と、求めた値と、注意を出す | `show_gauge`、`advice.py` の `find_cautions` |
| 5 | `fixes` | 直し方の表と、その理由の式を出す | `advice.py` の `find_powers`、`find_limits`、`find_proportion` |
| 6 | `equations` | 計算の式と答えを出す | `show_formulas`、`formulas.py` |
| 7 | `graph` | 選んだグラフを描く | `plots.py` の関数 |

marimo は、セルを書いた順に、上から並べます。この画面では、PC のような広い画面のときだけ、入力を左、結果を右に並べ替えています。並べ方は、[`app.css`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/app.css) に、セルの名前を使って書いてあります。

欄と「求める」のチェックは、ふつうの辞書に入れてあります。辞書の中の欄が変わっても、marimo は、それを使っているセルを動かしません。そこで、欄が変わったときに呼ばれる関数（`tell_change`）を付けておき、変わるたびに、`change_count` という数を1増やします。1のセルはこの数を使っているので、欄が変わるたびに動き直します。

marimo には、欄を束ねて、変わったことを自動で知らせる `marimo.ui.dictionary` もあります。しかし、計算している間に2つの欄を続けて変えると、先に変えた数字が捨てられて、画面の数字と計算が食い違うことがあったので、使っていません（marimo 0.26.1 で確かめました）。

判定と直し方を別のセルに分けているのは、直し方の計算に時間がかかるためです（値を変えながら、10回以上計算し直します）。分けておけば、先に判定が出て、その後から直し方が出ます。計算できないときに、理由と、計算できる組み合わせを調べるセル（`no_answer`）を分けているのも、同じ理由です。

欄に数字でない文字を打つと、1のセルの計算がエラーになります。このときは、エラーの文を `problem` という変数に入れて、次のセルへ渡します。3のセルは、`problem` に文が入っていれば、その文を画面に出して止まり、答えを使う4、5、7のセルも動きません。2と6のセルは、止めずに動かします。2を止めると、入力欄が消えて、数字を直せなくなるためです。6は、答えを入れずに、記号の式だけを出します。

## 3. 計算と判定は、tawami の関数に任せる

`calculation` のセルは、欄の値を集めると、`example.py` と同じように、断面、支え方、応力、疲労の4つの関数を並べます。「求める」を付けた値には、`unknown1` から `unknown4` を、順番に入れます。

```python
# tawami/screen/app.py
parts = [                                                                      # example.py と同じように、4つの関数を並べる
    section(**{_size_name: values[_size_name] for _size_name in first_sizes}),    # 例：rectangle(w=3.4, h=0.9)
    SUPPORTS[support_tabs.value](E=values["E"], l=values["l"], delta=values["delta"], F=values["F"]),
    tawami.bending_stress(sigma_B=values["sigma_B"], S=values["S"]),
    FATIGUES[use_choice.value](a=values["a"], b=values["b"], N=values["N"], S_f=values["S_f"]),
]
# …
table = advice.calculate_for_targets(parts, targets)
```

ここから先は、どのセルも、並べた関数（`parts`）と結果の表（`table`）を、`advice.py` などの関数に渡して、返ってきた答えを並べるだけです。判定や直し方の求め方は、[判定と直し方の求め方](advice.md)で説明しています。

計算と判定を画面のファイルに書かないのは、次の2つのためです。

- プログラムを書いて使うときも、操作画面と同じ判定と直し方が得られます。
- marimo は、まだ新しいライブラリで、版が変わると、画面の書き方や見た目が変わることがあります。画面が動かなくなっても、計算と判定は、そのまま使えます。`tests/test_package.py` が、marimo を読み込まずに計算できることを確かめています。

「求める」は、安全率も入れて3つ付けます。長方形の片持ち梁では、画面に出る式は9本で、そのうちの6本で、途中の値（ $I$ 、 $Z$ 、 $M$ 、 $\sigma$ 、 $\sigma_w$ 、 $\sigma_N$ ）が決まるので、自由に選べるのは、残りの3つです。断面によって式の本数は変わりますが、残りが3つになるのは同じです。4つ付けたときは、安全率の目標も使って解きます（[判定と直し方の求め方の5節](advice.md#5-目標を満たす値を求める)）。

## 4. 画面に出す数式

入力欄の下の「計算の式」は、計算に使う式とは別に、[`formulas.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/formulas.py) に、TeX（テフ）という、数式を文字で表す書き方で書いてあります。

```python
# tawami/screen/formulas.py
tawami.rectangle: [["I", r"\dfrac{<w> * <h>^3}{12}"], ["Z", r"\dfrac{<w> * <h>^2}{6}"]],
```

`<w>` や `<h>` は、変数が入る所を表します。ここを記号の $w$ に置き換えると記号の式に、計算に使った数値に置き換えると数値の式になります。「求める」を付けた変数は、記号も数値も青くします。1つの書き方から、次のように、記号の式、数値を入れた式、答えが並んだ形ができます。

$$
I = \frac{wh^3}{12} = \frac{3.4\times 0.9^3}{12} = 0.2066\ \text{[mm}^4\text{]}
$$

同じ式を2か所に書いているので、片方だけを直すと、画面の式と答えが食い違ってしまいます。これを防ぐために、`tests/test_formulas.py` が、画面の数式を計算し直して、計算の結果と合うかを確かめています。

## 5. 日本語と英語

アドレスの後ろに `?lang=en` と付けて開くと、英語の画面になります。`app.py` などには、日本語の文をそのまま書き、画面に出す直前に、`translate` という関数で英語に替えます。対訳は、[`english.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/english.py) に、次の形でまとめてあります。

```python
# tawami/screen/english.py
"### 材料": "### Material",
```

対訳を1つのファイルに分けてあるので、計算や判定のプログラムは、日本語だけで読み書きできます。文を足したときに、対訳を書き忘れると、`tests/test_english.py` が失敗して、足りない文を表示します。

## 6. そのほかのファイル

| ファイル | 中身 |
| :-- | :-- |
| [`pictures.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/pictures.py) | 断面と支え方を選ぶボタンの絵と、寸法の図 |
| [`app.css`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/app.css) | 文字の大きさ、色、並べ方。スマートフォンの狭い画面での並べ方も書いてある |
| [`web_preparing.html`](https://github.com/modelingdesign/tawami/blob/main/tawami/screen/web_preparing.html) | Web ページで、使えるようになるまでの間に出す案内（[Web ページの仕組み](web_page.md)） |
| [`__main__.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/__main__.py)（`tawami/` のすぐ下） | `tawami` と打ったときに、操作画面を開く |

---

[← 判定と直し方の求め方](advice.md) ｜ [材料、断面、文章の足し方 →](customize.md)
