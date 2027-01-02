# 材料、断面、文章の足し方

自分の使い方に合わせて、プログラムを直したり、足したりするときの手順を説明します。うまくいかなくても、元のファイルに戻せばやり直せるので、気軽に試してみてください。

## 1. 直した後は、テストで確かめる

プログラムを直すときは、まず、元のファイルを手元に用意します。[GitHub のページ](https://github.com/modelingdesign/tawami)の「Code」から「Download ZIP」を選んで取り出し、取り出したフォルダ（`example.py` のある所）で、次のように打つと、必要なライブラリが入ります。

```
pip install -r requirements.txt
```

直したプログラムの操作画面は、同じフォルダで、次のように打つと開きます。`tawami` とだけ打つと、[使い方](../README.md#使い方)の手順で入れた、直す前の画面が開くことがあるので、気を付けてください。

```
python -m tawami
```

プログラムを1か所直すと、気づかないうちに、別の所の答えが変わることがあります。そこで、答えの分かっている計算を自動で実行して、答えが変わっていないかを確かめる「テスト」を用意してあります。直す前と直した後に、同じフォルダで、次のように打ちます。

```
python -m pytest
```

最後の行に「80 passed」のように出れば、全部合格です（数は、テストを足すと増えます）。「failed」と出たときは、その上に、合わなかった所と値が表示されます。

表：テストのファイルと、確かめていること（ファイルは、[`tests/`](https://github.com/modelingdesign/tawami/tree/main/tests) にあります）

| ファイル | 確かめていること |
| :-- | :-- |
| `test_beam.py` | 計算の答えが、解説の式や、別の方法で計算した値と合うか。使えない値を書いたときに、止まるか |
| `test_plots.py` | グラフの線と点が、計算の結果と同じ所に描かれるか |
| `test_materials.py` | 材料の値が、解説の表と同じか |
| `test_advice.py` | 判定、直し方、強くする向きが正しいか。直し方の値で計算し直すと、目標を満たすか |
| `test_trouble.py` | 計算できないときの理由が正しいか。すすめた組み合わせで、本当に計算できるか |
| `test_report.py` | `solve_beam` が表示する文と値が正しいか |
| `test_texts.py` | 数値が、読みやすい文字に直るか |
| `test_formulas.py` | 画面の数式が、計算に使う式と合うか |
| `test_english.py` | 画面の文が、全部英語に直せるか |
| `test_app.py` | 操作画面の全部のセルが、エラーを出さずに動くか |
| `test_docs.py` | プログラムの解説に写した行が、実際のプログラムと同じか |
| `test_package.py` | 配布のための設定に、使うライブラリが全部書いてあるか。marimo が無くても計算できるか |

## 2. 材料を足す

計算するだけなら、材料を登録する必要はありません。関数の引数に、その材料の値を書けば計算できます。操作画面の選択肢に出したいときは、次の順に足します。

1. [`tawami/materials.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/materials.py) の `MATERIALS` に、次の形で足します。

    ```python
    "材料の名前": {
        "E": 弾性率, "sigma_B": 引張強さ,
        "one_way": [片振り用の a, 片振り用の b],
        "two_way": [両振り用の a, 両振り用の b],
        "target_S": 一発破壊に対する安全率の目標,
        "note": "画面に出す注意",
    },
    ```

2. 解説の3つの表（[4.5節](../theory/4_strength.md#45-元に戻る限界と安全率の目標)、[6.1節](../theory/6_materials.md#61-代表的な材料のs-n曲線の係数)、[6.4節](../theory/6_materials.md#64-弾性率と引張強さの目安)）にも、同じ値の行を足します。値の出典と試験の条件は、6章の[参考資料](../theory/6_materials.md#参考資料)に書きます。
3. `tawami/screen/english.py` の対訳表に、材料の名前と注意の英語を足します。
4. テストを実行します。2か3を忘れていると、`test_materials.py` か `test_english.py` が失敗します。

$a$ と $b$ を試験データから求める方法は[6.2節](../theory/6_materials.md#62-試験データから係数を求める)に、安全率の目標の決め方は[4.5節](../theory/4_strength.md#45-元に戻る限界と安全率の目標)にあります。

## 3. 断面を足す

例として、ひし形の断面を足します。幅を $w$ [mm]、高さを $h$ [mm]とすると、断面二次モーメント $I$ [mm⁴]と断面係数 $Z$ [mm³]は、次式になります。

$$
I = \frac{wh^3}{48}
$$

$$
Z = \frac{I}{h/2} = \frac{wh^2}{24}
$$

### 計算できるようにする

`tawami/sections.py` に、ほかの断面と同じ形の関数を足します。

```python
def diamond(w, h):
    figure = """
    ひし形断面
           .         ^
        .     .      |
     .           .   h
        .     .      |
           .         v
     <---- w ---->
    I = w*h^3 / 48
    Z = w*h^2 / 24
    """
    equations = [sympy.Eq(I, w*h**3/48),                       # 断面二次モーメント
                 sympy.Eq(Z, w*h**2/24)]                       # 断面係数
    variables = {"w": w, "h": h, "I": I, "Z": Z}
    return figure, equations, variables, diamond
```

最後の `diamond` は、関数自身の名前です。直し方を求めるときに、寸法を変えて、この関数をもう一度呼ぶために使います（[判定と直し方の求め方の3節](advice.md#3-値を1つだけ変えて計算し直す)）。

次に、`tawami/__init__.py` の、断面の関数を読み込んでいる行に、`diamond` を足します。これで、`solve_beam(diamond(w=5, h=2), …)` と書いて計算できるようになります。判定や直し方も、ほかの断面と同じように出ます。

`w` や `h` のような、今ある変数だけで表せない断面では、`tawami/variables.py` の `VARIABLE_INFO` に、新しい変数の単位と意味も足します。断面の関数の中だけで使う、途中の値の変数（T字形の `h_w` など）も、`variables.py` に用意します。また、新しい寸法の変数を、直し方の表にも出したいときは、[`advice.py`](https://github.com/modelingdesign/tawami/blob/main/tawami/advice.py) の最初にある `DESIGN_NAMES` と `LIMIT_NAMES` に足します。

断面の高さの変数は、`h`（円形なら `d`）という名前にしてください。「梁が短すぎる」などの注意を出すときに、断面の高さとして使うためです。

### 操作画面に出す

操作画面でも選べるようにするには、次の4つのファイルに足します。

`tawami/screen/formulas.py` の `SECTION_FORMULAS`：画面に出す数式

```python
    tawami.diamond: [["I", r"\dfrac{<w> * <h>^3}{48}"], ["Z", r"\dfrac{<w> * <h>^2}{24}"]],
```

`tawami/screen/pictures.py`：断面の形と、`DRAWINGS` に入れる寸法の図

```python
DIAMOND = f'<path d="M 40 75 L 90 40 L 140 75 L 90 110 Z" {SECTION}/>'
```

```python
    tawami.diamond: section_drawing(DIAMOND, BOX),
```

`tawami/screen/app.py` の `SECTIONS`：選ぶボタンと、欄に最初に入れておく寸法（足した順に並ぶので、最後の行に足します）

```python
        pictures.section_button(pictures.DIAMOND, translate("ひし形")): [tawami.diamond, {"w": 3, "h": 1.5}],
```

`tawami/screen/english.py` の `ENGLISH`：名前の英語

```python
    "ひし形": "Rhombus",
```

### 確かめる

テストにも、足した断面を入れておきます。`tests/test_beam.py` の `test_new_sections` では、断面を薄い帯に分けて足し合わせた値と比べるので、下の端から `y` の高さの所の幅を書きます。`tests/test_formulas.py` の `SECTION_SIZES` には、計算に使う寸法を書きます。

```python
        [tawami.diamond(w=w, h=h),                       lambda y: w*(1 - abs(2*y/h - 1))],
```

```python
    tawami.diamond: {"w": 5, "h": 2},
```

テストに合格したら、操作画面を開いて、足した断面を選んでみてください。最後に、[2.2節](../theory/2_sections.md#22-代表的な断面の式)の表に式を足します。

## 4. 支え方を足す

断面と同じ手順で、次のファイルに足します。

| ファイル | 足すもの |
| :-- | :-- |
| `tawami/supports.py` | 支え方の関数と、`forces_along_beam` の中の、せん断力と曲げモーメントの分布 |
| `tawami/__init__.py` | 関数を読み込む行 |
| `tawami/plots.py` | `plot_beam_forces` の、梁の図の描き方（端の支えと、力の矢印） |
| `tawami/screen/formulas.py` | `SUPPORT_FORMULAS` に、力 `F`、たわみ `delta`、曲げモーメント `M` の式 |
| `tawami/screen/pictures.py`、`app.py`、`english.py` | 選ぶボタンの絵、`SUPPORTS` の行、名前の英語 |
| `tests/test_beam.py` | `test_all_sections_and_supports` に、たわみと曲げモーメントの係数 |

解説では、[3.1節](../theory/3_supports.md#31-梁の計算式)の表に係数を足します。

## 5. 画面の文を直す

判定や注意の文は `tawami/advice.py` に、計算できない理由の文は `tawami/trouble.py` に、そのほかの画面の文は `tawami/screen/` の中にあります。直した文は、`tawami/screen/english.py` の対訳表でも直します。対訳表の左側には、画面に出す日本語と、1文字も違わない文を書きます。`<1>` は、数値や言葉が入る所を表します。

直した後は、操作画面を、日本語と、`?lang=en` を付けた英語の両方で開いて、見た目を確かめてください。

## 6. 同じ内容を、2か所に書いてある所

次のものは、使い道が違うので、2か所以上に書いてあります。片方を直したら、もう片方も直してください。

| 内容 | 1か所目 | 2か所目 | 食い違いを見つけるテスト |
| :-- | :-- | :-- | :-- |
| 断面、支え方、応力、疲労の式 | `sections.py` など（計算に使う） | `screen/formulas.py`（画面に出す） | `test_formulas.py` |
| 支え方の式 | `supports.py` の、支え方の関数 | 同じファイルの `forces_along_beam`（曲げモーメント図に使う） | `test_beam.py` |
| 疲労の式 | `fatigue.py` の、片振りと両振りの関数 | 同じファイルの `breaking_amplitude`（S-N曲線のグラフに使う）と `breaking_count`（判定の文に使う） | `test_plots.py`、`test_advice.py` |
| 材料の値 | `materials.py` | 解説の4.5節、6.1節、6.4節の表 | `test_materials.py` |
| プログラムの一部 | 元のプログラム | プログラムの解説 | `test_docs.py` |
| 使うライブラリ | `pyproject.toml`（配布するときに使う） | `requirements.txt` と、`tawami/__init__.py` の最初の印（Web ページに使う） | `test_package.py` |

---

[← 操作画面の仕組み](screen.md) ｜ [Web ページの仕組み →](web_page.md)
