r"""操作画面に出す日本語の文を、英語に直す

プログラムには、日本語の文をそのまま書き、英語は、下の対訳表 ENGLISH に「日本語の文: 英語の文」の形で書く。
画面に出す文を足したり直したりしたら、ここにも書く。書き忘れると、tests/test_english.py が失敗して、足りない文を教える。

対訳表の書き方
  1行（改行か <br> まで）ごとに、1つずつ書く。
  <1> や <2> ：数値や言葉が入る所。入った言葉も、対訳表で英語に直す（例：「約<1>くり返すと」は、「約17万回くり返すと」に合う）
  r"…"       ：\sigma のような、\ の入った数式を書くときに使う
"""
import re                           # 文の形が合うかを調べる（正規表現）ために使う
import plotly.graph_objects         # 英語に直したグラフを作るために使う

ENGLISH = {
    # 画面の題名と、使い方（app.py）
    "# tawami　梁の強度チェック": "# tawami: beam strength check",
    "[English](?lang=en)": "[日本語](?lang=ja)",                       # もう一方の言語の画面へのリンク
    "梁（はり）の曲げ応力、たわみ、安全率、疲労を計算します。分かっている値には、数字を入れてください。知りたい値には、「求める」にチェックを付けてください。":
        "Calculates the bending stress, deflection, safety factors, and fatigue of a beam. Enter the values you know, and check \"Solve\" for the values you want to find.",
    "- **チェックが1つ**：その値と、2つの安全率を計算して、壊れるかどうかを判定します。":
        "- **One box checked**: calculates that value and the two safety factors, and judges whether the beam will break.",
    "- **チェックが2つ**：安全率が、ちょうど目標になるように、2つの値を求めます（例：断面の高さと、押す力）。":
        "- **Two boxes checked**: finds both values so that the safety factors just meet their targets (for example, section height and force).",

    # 解説と、開発元へのリンク（app.py）
    "くわしいことは、次の所に書いてあります。": "To learn more:",
    "- **[解説](https://modelingdesign.github.io/tawami/docs/)**：使い方、計算の考え方、材料の値の出典":
        "- **[Guide](https://modelingdesign.github.io/tawami/docs/)**: how to use this page, theory, and sources of the material values (in Japanese. Your browser can translate it)",
    "- **設計例**：[板バネ式ボタン](https://modelingdesign.github.io/tawami/docs/examples/button.html)、[棚板](https://modelingdesign.github.io/tawami/docs/examples/shelf.html)（この画面を使って、寸法を決める手順）":
        "- **Design examples**: [button spring](https://modelingdesign.github.io/tawami/docs/examples/button.html), [shelf board](https://modelingdesign.github.io/tawami/docs/examples/shelf.html) (step by step, using this page)",
    "- **[GitHub](https://github.com/modelingdesign/tawami)**：プログラムと、開発元への連絡先": "- **[GitHub](https://github.com/modelingdesign/tawami)**: source code, and where to contact the developer",

    # 計算に入っていないこと（app.py）
    "**「壊れません」と出ても、次のことは計算に入っていないので、別に確かめてください。**":
        "**Even if the result says \"Will not break\", check the following separately. They are not included in the calculation.**",
    "- **大きなたわみ**：たわみが長さの1/10（両端固定梁では、断面の高さの半分）より大きいと、計算と実物の差が大きくなります。":
        "- **Large deflection**: if the deflection is more than 1/10 of the length (or half the section height for a fixed-fixed beam), the results differ more from reality.",
    "- **短い梁**：長さが断面の高さの10倍より短いと、計算と実物の差が大きくなります。":
        "- **Short beams**: if the length is less than 10 times the section height, the results differ more from reality.",
    "- **弱くなる原因**：角や傷、寸法のばらつき、温度、薬品、力をかけたままにすること。どれも、計算より早く壊れる原因になります。":
        "- **Things that weaken the part**: sharp corners, scratches, dimensional variation, temperature, chemicals, and constant load. Any of these can make it break earlier than calculated.",
    "- **くり返す回数**：1万回から100万回くらいの範囲を外れると、計算の誤差が大きくなります。":
        "- **Number of cycles**: outside the range of about 10,000 to 1,000,000 cycles, the error becomes larger.",
    "計算結果は目安です。最後は、試作品で確かめてください。人のけがや事故につながる部品は、この計算だけで決めないでください。":
        "The results are estimates. Always confirm them with a prototype. Do not rely on this calculation alone for parts whose failure could cause injury or an accident.",

    # 材料（app.py と materials.py）
    "### 材料": "### Material",
    "<small>選ぶと、弾性率、引張強さ、S-N曲線の係数、安全率の目標に、目安の値が入ります。使う銘柄の値が分かるときは、直してください。<1></small>":
        "<small>Choosing a material fills in typical values for the elastic modulus, tensile strength, S-N curve coefficients, and target safety factors. If you know the values for your grade, replace them. <1></small>",
    "ABS樹脂": "ABS",
    "PC/ABS樹脂": "PC/ABS",
    "ポリプロピレン（PP）": "Polypropylene (PP)",
    "ポリアセタール（POM）": "Polyacetal (POM)",
    "ポリアミド66（ナイロン66）": "Polyamide 66 (nylon 66)",
    "ステンレス鋼 SUS430": "Stainless steel 430 (SUS430)",
    "ステンレス鋼 SUS304L（板）": "Stainless steel 304L, sheet (SUS304L)",
    "ステンレス鋼 SUS304L（冷間引抜き棒）": "Stainless steel 304L, cold-drawn bar (SUS304L)",
    "アルミニウム合金 A5052-H34（板）": "Aluminum alloy 5052-H34, sheet",
    "アルミニウム合金 A6063-T6、A6005C-T5": "Aluminum alloys 6063-T6 and 6005C-T5",
    "アルミニウム合金 A6061-T6": "Aluminum alloy 6061-T6",
    "鉄鋼 SS400": "Structural steel SS400 (JIS)",
    "反対側にも力をかける場合の疲労の値は、片側だけの場合の値で代用しています。":
        "For force in both directions, the fatigue values for one direction are used as a substitute.",
    "疲労に弱い材料です。引張強さはABS樹脂と同じくらいですが、100万回では、半分以下の応力で壊れます。":
        "This material is weak against fatigue. Its tensile strength is similar to ABS, but at 1,000,000 cycles it breaks at less than half the stress.",
    "ガラス繊維などを混ぜていない材料の値です。": "Values for material without glass fiber or other fillers.",
    "疲労に強い樹脂です。": "This plastic resists fatigue well.",
    "湿気を吸った、普段の状態の値です。軟らかく、伸びやすいので、一発破壊に対する安全率の目標を、大きくしています。片側だけに力をかける場合の疲労の値は、反対側にもかける場合の値で代用しています。危険側になることがあるので、余裕を多めに見てください。":
        "Values for the normal condition, with absorbed moisture. This material is soft and stretches easily, so the target static safety factor is set higher. For force in one direction, the fatigue values for both directions are used as a substitute. This can be on the unsafe side, so allow extra margin.",
    "切ったままの縁や傷があると、計算より小さい応力で、疲労で壊れることがあります。":
        "As-cut edges or scratches can cause fatigue failure at a lower stress than calculated.",
    "軟らかく、曲がったまま戻らなくなりやすいので、一発破壊に対する安全率の目標を、大きくしています。":
        "This material is soft and easily stays bent, so the target static safety factor is set higher.",
    "引き抜いて硬くした棒の値です。軟らかい板には、「SUS304L（板）」を選んでください。":
        "Values for bar hardened by cold drawing. For soft sheet, choose \"Stainless steel 304L, sheet\".",
    "片側だけに力をかける場合の疲労の値は、反対側にもかける場合の値で代用しています。切ったままの縁や傷があると、計算より小さい応力で壊れることがあります。":
        "For force in one direction, the fatigue values for both directions are used as a substitute. As-cut edges or scratches can cause failure at a lower stress than calculated.",
    "押出形材（決まった断面の、長い材料）に、よく使われる合金です。切ったままの縁や傷があると、計算より小さい応力で壊れることがあります。":
        "These alloys are often used for extrusions (long bars with a constant cross-section). As-cut edges or scratches can cause failure at a lower stress than calculated.",
    "疲労の値は、試験の値ではなく、引張強さから推定した値です。": "The fatigue values are not test results. They are estimated from the tensile strength.",

    # 1から4の見出しと、説明（app.py）
    "### 1　断面 <small>から、梁の曲がりにくさを計算する</small>": "### 1. Cross-section <small>sets how hard the beam is to bend</small>",
    "### 2　支え方と力 <small>から、梁を曲げようとする力を計算する</small>": "### 2. Supports and force <small>set the bending moment on the beam</small>",
    "### 3　一発破壊 <small>1回だけ力をかけて、壊れないかを計算する</small>": "### 3. Static failure <small>does it break under a single load?</small>",
    "### 4　疲労破壊 <small>くり返し力をかけて、壊れないかを計算する</small>": "### 4. Fatigue failure <small>does it break under repeated loads?</small>",
    "<small>大きくたわむ（大変形）と、計算と実物がずれます。たわみの目安は長さの1/10まで、両端固定梁では断面の高さの半分までです（超えると、応力が計算より大きくなる）。</small>":
        "<small>With a large deflection, the results differ from reality. As a guide, keep the deflection within 1/10 of the length, or within half the section height for a fixed-fixed beam (beyond that, the actual stress is higher than calculated).</small>",
    "<small>目標は、割れないことだけでなく、曲がったまま戻らなくなることも防げる大きさにします。</small>":
        "<small>Set the target high enough to prevent not only breaking, but also staying bent.</small>",
    "<small>a と b は、くり返しの試験から求めた線（S-N曲線）の、高さと傾きです。材料と、力のかけ方で変わります。</small>":
        "<small>a and b are the height and slope of the line (S-N curve) found by fatigue tests. They depend on the material and the direction of the force.</small>",

    # 形と、力のかけ方ごとの注意（formulas.py）
    "<small><1></small>": "<small><1></small>",
    "<small><1>": "<small><1>",                                          # <br> で2行に分けた注意の、1行目
    "<1></small>": "<1></small>",                                        # 同じく、2行目
    "薄い板は、計算より先に、波打つように曲がって壊れることがあります。板の、端が支えられていない部分の長さは、厚みの6倍（金属は13倍）までを目安にしてください。":
        "Thin plates can buckle (bend into waves) and fail earlier than calculated. As a guide, keep the unsupported part of a plate within 6 times its thickness (13 times for metals).",
    "**横に動かないように、ほかの部品で支えているときの計算です。** 支えが無いと、真下に押しても斜めに曲がり、同じ力でも、応力が最大で約1.4倍になります。":
        "**This assumes that other parts keep the beam from moving sideways.** Without support, it bends at an angle even when pushed straight down, and the stress can be up to about 1.4 times higher for the same force.",
    "**ねじれないように、ほかの部品で支えているときの計算です。** 支えが無いと、真ん中を押しても、ねじれます。":
        "**This assumes that other parts keep the beam from twisting.** Without support, it twists even when pushed at the middle.",
    r"$F$ は、全体にかかる力の合計です。$\delta$ は、一番たわむ所（片持ち梁は先端、ほかは中央）のたわみです。":
        r"$F$ is the total force on the whole beam. $\delta$ is the largest deflection (at the tip of a cantilever, or at the center of the others).",
    "力が決まっているときは、1か所を押す方が、応力もたわみも大きくなります。たわみが決まっているときは、片持ち梁と両端固定梁では逆に、全体に力をかける方が、応力が大きくなります。":
        "When the force is fixed, pushing at one point gives higher stress and larger deflection. When the deflection is fixed, it is the opposite for cantilever and fixed-fixed beams: force on the whole beam gives higher stress.",

    # 選ぶボタンと、欄（app.py）
    "長方形": "Rectangle",
    "中空長方形": "Box",
    "円形": "Circle",
    "中空円形": "Pipe",
    "楕円形": "Ellipse",
    "三角形": "Triangle",
    "台形": "Trapezoid",
    "T字形": "T-shape",
    "逆U字形": "Inverted U",
    "逆L字形": "Inverted L",
    "I字形": "I-shape",
    "H字形": "H-shape",
    "コの字形": "C-shape",
    "片持ち梁<small>片方を固定、先端に力</small>": "Cantilever<small>Force at the tip</small>",
    "両端単純支持梁<small>載せるだけ、中央に力</small>": "Simply supported<small>Force at the center</small>",
    "両端固定梁<small>両端を固定、中央に力</small>": "Fixed-fixed<small>Force at the center</small>",
    "片持ち梁<small>片方を固定、全体に力</small>": "Cantilever<small>Force on the whole beam</small>",
    "両端単純支持梁<small>載せるだけ、全体に力</small>": "Simply supported<small>Force on the whole beam</small>",
    "両端固定梁<small>両端を固定、全体に力</small>": "Fixed-fixed<small>Force on the whole beam</small>",
    "片側だけに力をかける（片振り）": "Force in one direction only (zero-to-max)",
    "反対側にも、同じだけ力をかける（両振り。往復で1回と数える）": "Equal force in both directions (fully reversed; back and forth counts as one cycle)",
    "求める": "Solve",
    "[万回]": "[million cycles]",
    "の目標": "(target)",
    "以上": "or more",
    "以下": "or less",

    # 変数の意味（variables.py）と、結果の表の見出し（solver.py）
    "断面の幅": "Section width",
    "断面の高さ": "Section height",
    "内側（穴）の幅": "Hole width",
    "内側（穴）の高さ": "Hole height",
    "狭い方の幅": "Narrow width",
    "横の板の厚み": "Flange thickness",
    "縦の板の厚み": "Web thickness",
    "縦の板の高さ": "Web height",
    "横の板の幅": "Flange width",
    "断面積": "Cross-section area",
    "中立軸から遠い方の端までの距離": "Distance from the neutral axis to the far edge",
    "断面の直径": "Section diameter",
    "内側（穴）の直径": "Hole diameter",
    "断面二次モーメント": "Second moment of area",
    "断面係数": "Section modulus",
    "弾性率": "Elastic modulus",
    "梁の長さ": "Beam length",
    "押した所のたわみ": "Deflection at the load",
    "押す力": "Force",
    "曲げモーメントの最大値": "Maximum bending moment",
    "曲げ応力の最大値": "Maximum bending stress",
    "引張強さ": "Tensile strength",
    "一発破壊に対する安全率": "Static safety factor",
    "S-N曲線の係数": "S-N curve coefficient",
    "S-N曲線の指数": "S-N curve exponent",
    "繰り返し回数": "Number of cycles",
    "応力振幅": "Stress amplitude",
    "平均応力": "Mean stress",
    "両振りの疲労強度": "Fatigue strength, fully reversed",
    "N 回で壊れる応力": "Stress that breaks it in N cycles",
    "疲労破壊に対する安全率": "Fatigue safety factor",
    "値": "Value",
    "単位": "Unit",
    "意味": "Meaning",
    "[回]": "[cycles]",
    "<th><1></th>": "<th><1></th>",                                      # 結果の表の、見出し
    "<td><1></td>": "<td><1></td>",                                      # 結果の表の、1つのます

    # 計算の式の説明（formulas.py）
    "横の板の厚みを除いた高さ": "Height without the flange thickness",
    "縦の板の厚みを除いた幅": "Width without the web thickness",
    "横の板と、縦の板の合計": "Flange + web",
    "中立軸は、曲げても伸び縮みしない所": "The neutral axis does not stretch or shrink when the beam bends",
    "大きいほど、曲がりにくい": "Larger means stiffer",
    "大きいほど、応力が小さくなる": "Larger means lower stress",
    "δ だけたわませるのに必要な力（I は 1 の値）": "Force needed to deflect the beam by δ (I is from step 1)",
    "F の力をかけたときに、たわむ量（I は 1 の値）": "Deflection under the force F (I is from step 1)",
    "梁を曲げようとする力の大きさ": "How strongly the force tries to bend the beam",
    "断面の上と下の端に働く力の強さ（M は 2、Z は 1 の値）": "Stress at the top and bottom of the section (M is from step 2, Z is from step 1)",
    "1 未満なら、1回で壊れる": "Below 1, it breaks under a single load",
    "反対側にも力をかけるとき、N 回で壊れる応力": "Stress that breaks it in N cycles, with force in both directions",
    "上の値を、選んだ力のかけ方に合わせて直したもの": "The value above, adjusted to the selected direction of the force",
    "1 未満なら、N 回までに壊れる": "Below 1, it breaks before N cycles",
    "○": "✓",                                                            # 目標を満たしている印
    "×": "✗",                                                            # 目標を満たしていない印

    # 判定（app.py と advice.py）
    "× 壊れます": "✗ Will break",
    "△ 曲がったまま、戻らないおそれがあります": "⚠ May stay bent",
    "△ 余裕が足りません": "⚠ Not enough margin",
    "○ 壊れません": "✓ Will not break",
    "1回力をかけただけで、壊れる計算です。": "The calculation shows that it breaks under a single load.",
    "<1>、疲労で壊れる計算です。<2>まで、もちません。": "The calculation shows that it breaks by fatigue <1>. It does not last <2>.",
    "1000回もくり返さないうちに": "in less than 1,000 cycles",
    "約<1>くり返すと": "after about <1>",
    "<1>くり返しても壊れない計算ですが、応力が大きいので、力を抜いても、元の形に戻らないおそれがあります。":
        "The calculation shows that it lasts <1>, but the stress is high, so it may not return to its original shape when the force is removed.",
    "<1>くり返しても壊れない計算ですが、材料のばらつきや、計算と実物の差を考えると、余裕が足りません。":
        "The calculation shows that it lasts <1>, but there is not enough margin for material variation and the difference between calculation and reality.",
    "<1>くり返しても、壊れない計算です。たわみが大きすぎないかと、くり返した後に元の形へ戻るかは、別に確かめてください。":
        "The calculation shows that it lasts <1>. Check separately that the deflection is not too large, and that the part returns to its original shape after repeated use.",
    "<1>（目標 <2> 以上）": "<1> (target: <2> or more)",
    "、": ", ",

    # 入力の間違いの知らせ（app.py、advice.py、solver.py）
    "## 入力を確かめてください": "## Please check your input",
    "「<1>」には、数字だけを書いてください（例：0.7）。": "Enter only a number in \"<1>\" (for example, 0.7).",
    "「<1>」には、0 より大きい数字を書いてください。": "Enter a number greater than 0 in \"<1>\".",
    "「求める」のチェックは、1つか2つにしてください（いまは<1>個です）。": "Check \"Solve\" for one or two values (now: <1>).",
    "数字が大きすぎるか、小さすぎて、計算できません。けたを見直してください。": "The numbers are too large or too small to calculate. Check the number of digits.",
    "<1>より小さくなるように、数字を見直してください。": "Check the numbers: <1>.",
    "穴の幅が、断面の幅": "the hole width must be smaller than the section width",
    "穴の高さが、断面の高さ": "the hole height must be smaller than the section height",
    "穴の直径が、断面の直径": "the hole diameter must be smaller than the section diameter",
    "狭い方の幅が、断面の幅": "the narrow width must be smaller than the section width",
    "横の板（<1>枚）の厚みの合計が、断面の高さ": "the total flange thickness (<1> plate(s)) must be smaller than the section height",
    "縦の板（<1>枚）の厚みの合計が、断面の幅": "the total web thickness (<1> plate(s)) must be smaller than the section width",
    "答えが見つかりません。0 や実現できない数値が無いか、知りたい値の選び方がそれでよいかを見直してください":
        "No answer was found. Check for values that are 0 or impossible, and check that you chose the right values to solve for.",

    # 直し方（app.py と formulas.py）
    "### 変えてよい範囲（どれか1つを変えるとき）": "### Allowable range (when changing only one of these)",
    "### 直し方（どれか1つを変える）": "### How to fix it (change one of these)",
    "| 変える所 | 目標を満たす値 | そのときの<1> |": "| Change | To meet the targets | <1> at that value |",
    "| <1> | **<2> 以上** | <3> |": "| <1> | **<2> or more** | <3> |",
    "| <1> | **<2> 以下** | <3> |": "| <1> | **<2> or less** | <3> |",
    r"たわみが決まっているとき、1 から 3 の式をまとめると、曲げ応力は $\sigma = \dfrac{C E e \delta}{l^2}$ になります（$C$：支え方で決まる数、$e$：中立軸から遠い方の端までの距離）。":
        r"When the deflection is fixed, steps 1 to 3 combine into the bending stress $\sigma = \dfrac{C E e \delta}{l^2}$ ($C$: a constant set by the supports, $e$: the distance from the neutral axis to the far edge).",
    "長さの2乗で割るので、**長くする**のが、一番応力を下げやすい方法です。厚くすると、逆に応力が大きくなります。幅は、変えても応力はほとんど変わらず、力だけが変わります。":
        "Because the length is squared in the denominator, **making the beam longer** is the easiest way to lower the stress. Making it thicker raises the stress. Changing the width hardly changes the stress, only the force.",
    r"力が決まっているとき、1 から 3 の式をまとめると、曲げ応力は $\sigma = \dfrac{F l}{C Z}$ になります（$C$：支え方で決まる数）。":
        r"When the force is fixed, steps 1 to 3 combine into the bending stress $\sigma = \dfrac{F l}{C Z}$ ($C$: a constant set by the supports).",
    "断面係数 $Z$ は、厚くすると大きく増えるので、**厚くする**のが、一番応力を下げやすい方法です。短くしても、応力は下がります。":
        "The section modulus $Z$ grows quickly with thickness, so **making the beam thicker** is the easiest way to lower the stress. Making it shorter also lowers the stress.",

    # グラフを選ぶボタン（app.py）
    "梁の図と、かかる力": "Beam and forces",
    "寸法を変えたときの安全率": "Safety factor by dimension",
    "修正グッドマン線図": "Modified Goodman diagram",
    "S-N曲線": "S-N curve",
    "計算した値": "Calculated values",
    "変える所：": "Change:",

    # 梁の図と、かかる力のグラフ（plots.py）
    "せん断力図と、曲げモーメント図": "Shear force and bending moment diagrams",
    "橙の点：曲げモーメントが最大（<1>）": "Orange dot: maximum bending moment (<1>)",
    "せん断力図": "Shear force diagram",
    "曲げモーメント図": "Bending moment diagram",
    "押す力 <1>、たわみ <2>": "Force <1>, deflection <2>",
    "合計の押す力 <1>、たわみ <2>": "Total force <1>, deflection <2>",
    "長さ": "Length",
    "左端からの位置": "Position from the left end",
    "左端から": "From the left end:",
    "せん断力": "Shear force",
    "曲げモーメント": "Bending moment",

    # 寸法を変えたときの安全率のグラフ（plots.py）
    "<1> を変えたときの安全率": "<1>: effect on the safety factors",
    "青も橙も、線が同じ色の点線より上にある寸法なら、目標を満たす": "The targets are met where each line is above the dashed line of the same color",
    "安全率": "Safety factor",
    "S：一発破壊に対する安全率": "S: static safety factor",
    "S の目標：<1>": "Target for S: <1>",
    "S_f：疲労破壊に対する安全率": "S_f: fatigue safety factor",
    "S_f の目標：<1>": "Target for S_f: <1>",
    "今の値": "Current value",

    # 修正グッドマン線図と、S-N曲線（plots.py）
    "片振り": "zero-to-max",
    "両振り": "fully reversed",
    "修正グッドマン線図（<1>、<2>）": "Modified Goodman diagram (<1>, <2>)",
    "S-N曲線（<1>、<2>）": "S-N curve (<1>, <2>)",
    "疲労破壊に対する安全率 S_f = <1>（1 未満なら途中で壊れる）": "Fatigue safety factor S_f = <1> (below 1, it breaks early)",
    "片振りで壊れる境目（塗った範囲なら壊れない）": "Breaking limit, zero-to-max (safe in the shaded area)",
    "両振りで壊れる境目（塗った範囲なら壊れない）": "Breaking limit, fully reversed (safe in the shaded area)",
    "<1>で壊れる境目（塗った範囲なら壊れない）": "Breaking limit at <1> (safe in the shaded area)",
    "<1>の線（力を大きくすると、この上を動く）": "Line for <1> (the beam moves along it as the force increases)",
    "ちょうど<1>で壊れる応力": "Stress that breaks it in exactly <1>",
    "ちょうど<1>で壊れる応力振幅": "Stress amplitude that breaks it in exactly <1>",
    "この梁": "This beam",
    "この梁の応力": "Stress in this beam",
    "この梁の応力振幅（<1>の所）": "Stress amplitude in this beam (at <1>)",
    "繰り返し回数 [回]": "Number of cycles",
    "1千": "10³", "1万": "10⁴", "10万": "10⁵", "100万": "10⁶", "1千万": "10⁷", "1億": "10⁸", "10億": "10⁹", "100億": "10¹⁰", "1千億": "10¹¹", "1兆": "10¹²",
}

# <1> などの入った文を、「<1> の所には、どんな文字が入ってもよい」という形（正規表現）に直しておく：[[文の形, 英語の文], …]
SENTENCE_FORMS = []
for japanese, english in ENGLISH.items():
    if "<1>" in japanese:
        SENTENCE_FORMS.append([re.compile(re.sub("<[0-9]>", "(.+)", re.escape(japanese))), english])


def count_to_english(number_text, unit_text):
    """「100万回」を「1,000,000 cycles」に直す（number_text：100、unit_text：万）"""
    number = float(number_text.replace(",", ""))*{"億": 1e8, "万": 1e4, "": 1}[unit_text]
    return f"{number:,.0f} cycles"                                         # 「,」：3桁ごとに区切る。「.0f」：小数点より下を出さない


def line_to_english(line):
    """1行の文を、英語に直す（対訳表に無い文は、日本語のまま返す）"""
    if line in ENGLISH:                                                    # 同じ文が、対訳表にある
        return ENGLISH[line]
    if line.isascii():                                                     # 英語の文字と数字だけなら、直す所は無い
        return line
    count = re.fullmatch("([0-9,.]+)(億|万|)回", line)                     # 「100万回」のような回数
    if count:
        return count_to_english(count[1], count[2])
    for sentence_form, english in SENTENCE_FORMS:                          # <1> などの入った文と、形が合う
        found = sentence_form.fullmatch(line)
        if found:
            for number, part in enumerate(found.groups(), start=1):        # <1>、<2>、… の所に入っていた言葉も、英語に直して入れる
                english = english.replace(f"<{number}>", line_to_english(part))
            return english
    if " " in line:                                                        # 「断面の高さ h [mm]」のような並びは、空白で分けて、1つずつ直す
        return " ".join(line_to_english(word) for word in line.split(" "))
    return line


def to_english(text):
    """日本語の文章を、英語に直す（改行と <br> で分けて、1行ずつ直す）"""
    pieces = re.split(r"(\n\s*|<br>)", text)                               # かっこで囲むと、区切りの改行と <br> も、リストに残る
    return "".join(line_to_english(piece) for piece in pieces)


def all_to_english(value):
    """辞書やリストの中にある文を、全部英語に直す（グラフの中身は、辞書やリストが何重にも入った形をしているので、自分をもう一度呼んで、奥まで調べる）"""
    if isinstance(value, str):
        return to_english(value)
    if isinstance(value, dict):
        return {name: all_to_english(part) for name, part in value.items()}
    if isinstance(value, (list, tuple)):
        return [all_to_english(part) for part in value]
    return value                                                           # 数値などは、そのまま返す


def graph_to_english(graph):
    """グラフの中の文（題名、軸の名前、線の説明など）を、全部英語に直したグラフを返す"""
    return plotly.graph_objects.Figure(all_to_english(graph.to_dict()))
