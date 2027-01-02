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
    "[使い方](https://modelingdesign.github.io/tawami/docs/screen_guide.html) [解説](https://modelingdesign.github.io/tawami/docs/) [設計例：ボタン](https://modelingdesign.github.io/tawami/docs/examples/button.html) [設計例：棚板](https://modelingdesign.github.io/tawami/docs/examples/shelf.html) [GitHub](https://github.com/modelingdesign/tawami)":
        "Japanese guides (your browser can translate them): [How to use](https://modelingdesign.github.io/tawami/docs/screen_guide.html) [Theory](https://modelingdesign.github.io/tawami/docs/) [Example: button](https://modelingdesign.github.io/tawami/docs/examples/button.html) [Example: shelf](https://modelingdesign.github.io/tawami/docs/examples/shelf.html) [GitHub](https://github.com/modelingdesign/tawami)",
    "[English](?lang=en)": "[日本語](?lang=ja)",                       # もう一方の言語の画面へのリンク
    "材料と形を選び、分かっている数字を入れます。知りたい値には「求める」を付けます。**寸法に付けると、安全率の目標を満たす寸法**が出ます。最初に入っているのは、練習用の数字です。":
        "Choose a material and a shape, and enter the numbers you know. Check \"Solve\" for the values you want. **Check it for a dimension to find the size that meets the target safety factors.** The numbers shown first are only an example.",

    # 計算に入っていないこと（app.py）
    "**「壊れません」と出ても、大きなたわみ、短い梁、角や傷、温度や薬品などは、計算に入っていません。最後は、試作品で確かめてください。**":
        "**Even if the result says \"Will not break\", large deflection, short beams, sharp corners, scratches, temperature, and chemicals are not included. Always confirm with a prototype.**",
    "くわしく": "Details",
    "- **大きなたわみ**：たわみが長さの1/10（両端固定梁では、断面の高さの半分）より大きいと、計算と実物の差が大きくなります。":
        "- **Large deflection**: if the deflection is more than 1/10 of the length (or half the section height for a fixed-fixed beam), the results differ more from reality.",
    "- **短い梁**：長さが断面の高さの10倍より短いと、計算と実物の差が大きくなります。":
        "- **Short beams**: if the length is less than 10 times the section height, the results differ more from reality.",
    "- **弱くなる原因**：角や傷、寸法のばらつき、温度、薬品、力をかけたままにすること。どれも、計算より早く壊れる原因になります。":
        "- **Things that weaken the part**: sharp corners, scratches, dimensional variation, temperature, chemicals, and constant load. Any of these can make it break earlier than calculated.",
    "- **くり返す回数**：1万回から100万回くらいの範囲を外れると、計算の誤差が大きくなります。":
        "- **Number of cycles**: outside the range of about 10,000 to 1,000,000 cycles, the error becomes larger.",
    "計算結果は目安です。人のけがや事故につながる部品は、この計算だけで決めないでください。":
        "The results are estimates. Do not rely on this calculation alone for parts whose failure could cause injury or an accident.",

    # 材料（app.py と materials.py）
    "### 材料": "### Material",
    "目安の値です。使う銘柄の値が分かるときは、直してください。<1>": "Typical values. Replace them if you know the values for your grade. <1>",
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

    # 1から4の見出し（app.py）
    "### 1　断面": "### 1. Section",
    "### 2　支え方と力": "### 2. Supports and force",
    "### 3　一発破壊": "### 3. Static failure",
    "### 4　疲労破壊": "### 4. Fatigue failure",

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
    "片持ち梁<small>先端に力</small>": "Cantilever<small>Load at tip</small>",
    "両端単純支持梁<small>中央に力</small>": "Simply supported<small>Load at center</small>",
    "両端固定梁<small>中央に力</small>": "Fixed-fixed<small>Load at center</small>",
    "片持ち梁<small>全体に力</small>": "Cantilever<small>Distributed load</small>",
    "両端単純支持梁<small>全体に力</small>": "Simply supported<small>Distributed load</small>",
    "両端固定梁<small>全体に力</small>": "Fixed-fixed<small>Distributed load</small>",
    "押して離す（片振り）": "One way (zero-to-max)",
    "反対側にも押す（両振り）": "Both ways (fully reversed)",
    "回数は、往復で1回と数えます。": "Back and forth counts as one cycle.",
    "求める": "Solve",
    "[万回]": "[million cycles]",
    "安全率の目標": "Target",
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
    "<1>くり返すと、ちょうど壊れる計算です。余裕は、まったくありません。": "The calculation shows that it breaks at exactly <1>. There is no margin at all.",
    "1回力をかけても、壊れない計算です。くり返し力をかけるときは、疲労の関数も並べて確かめてください。":
        "The calculation shows that it withstands a single load. If the load is repeated, add a fatigue function and check again.",
    "<1>壊れない計算ですが、応力が大きいので、力を抜いても、元の形に戻らないおそれがあります。":
        "The calculation shows that it withstands <1>, but the stress is high, so it may not return to its original shape when the force is removed.",
    "<1>壊れない計算ですが、材料のばらつきや、計算と実物の差を考えると、余裕が足りません。":
        "The calculation shows that it withstands <1>, but there is not enough margin for material variation and the difference between calculation and reality.",
    "<1>、壊れない計算です。たわみが大きすぎないかと、くり返した後に元の形へ戻るかは、別に確かめてください。":
        "The calculation shows that it withstands <1>. Check separately that the deflection is not too large, and that the part returns to its original shape after repeated use.",
    "1回力をかけても": "a single load",
    "<1>くり返しても": "<1>",
    "目標 <1>": "Target <1>",
    "求めた値：": "Solved: ",
    "、": ", ",

    "**⚠ 計算と実物の差が、大きくなります**": "**⚠ The results will differ more from reality**",
    "たわみが、断面の高さの半分（<1>）より大きい": "The deflection is more than half the section height (<1>)",
    "たわみが、長さの1/10（<1>）より大きい": "The deflection is more than 1/10 of the length (<1>)",
    "長さが、断面の高さの<1>倍（<2>）より短い": "The length is less than <1> times the section height (<2>)",
    "繰り返し回数が、1万回から100万回の範囲の外にある": "The number of cycles is outside the range of 10,000 to 1,000,000",

    # 入力の間違いの知らせ（app.py、solver.py）
    "# △ 入力を直してください": "# ⚠ Please correct the input",
    "「<1>」には、数字だけを書いてください（例：0.7）。": "Enter only a number in \"<1>\" (for example, 0.7).",
    "「<1>」には、0 より大きい数字を書いてください。": "Enter a number greater than 0 in \"<1>\".",
    "「<1>」の数字が、<2>。けたを見直してください。": "The number in \"<1>\" is <2>. Check the number of digits.",
    "小さすぎます": "too small",
    "大きすぎます": "too large",
    "安全率に数字を入れたときは、その安全率になる寸法や回数を求めます。断面の高さや梁の長さなど、知りたい値に、あと<1>つ、「求める」を付けてください。":
        "When you type a safety factor, the dimensions or cycles that give it are solved. Check \"Solve\" for <1> more value(s), such as the section height or the beam length.",
    "「求める」は、安全率のほかに、2つまでです。いま、<1>に付いています。どれかを外してください。": "Besides the safety factors, you can check \"Solve\" for up to two values. Now it is checked for <1>. Uncheck one of them.",
    "「求める」が多すぎます。いま、安全率のほかに、<1>に付いています。どれかを外してください。": "\"Solve\" is checked for too many values. Besides the safety factors, it is checked for <1>. Uncheck one of them.",
    "「求める」が、安全率のほかに、1つも付いていません。知りたい値に付けてください。ふつうは「押す力」か「押した所のたわみ」に付けます（片方を決めると、もう片方が決まるため）。":
        "\"Solve\" is not checked for any value other than the safety factors. Check it for the value you want. Usually this is \"Force\" or \"Deflection at the load\" (one of them decides the other).",
    "式が <1> 本で、求める変数が <2> 個です。同じ数になるように、unknown の数を見直してください": "There are <1> equations and <2> unknowns. Change the number of unknowns so that they match.",
    "答えが見つかりません。0 や実現できない数値が無いか、知りたい値の選び方がそれでよいかを見直してください": "No answer was found. Check for zeros and impossible numbers, and check which values you want to solve.",
    "<1> <2> には、0 より大きい数値を書いてください。": "Enter a number greater than 0 for <2> (<1>).",
    "<1> <2> [mm] を、<3> <4> [mm] より小さくしてください。": "Make the <1> (<2> [mm]) smaller than the <3> (<4> [mm]).",
    "穴の幅": "hole width",
    "穴の高さ": "hole height",
    "穴の直径": "hole diameter",
    "横の板（<1>枚）の厚みの合計": "total flange thickness (<1> plate(s))",
    "縦の板（<1>枚）の厚みの合計": "total web thickness (<1> plate(s))",

    # 計算できないときの、理由と、計算できる組み合わせ（app.py と trouble.py）
    "# △ 計算できません": "# ⚠ No answer",
    "理由と、計算できる組み合わせを調べて、下に出します（数秒かかることがあります）。": "Looking for the reason and for combinations that work. They will appear below (this can take a few seconds).",
    "**理由**：<1>": "**Why**: <1>",
    "力とたわみの、両方が数値で決まっています。今の寸法で <1> たわませるには、<2> の力が要るので、決めた力の <3> と合いません。押す力か、押した所のたわみの、どちらかを求めてください。":
        "Both the force and the deflection are fixed. With these dimensions, a deflection of <1> needs a force of <2>, which does not match the fixed force of <3>. Solve for either the force or the deflection.",
    "<1>をどう変えても、<2> たわませるのに必要な力は、<3>。決めた力の <4> と合いません。":
        "However \"<1>\" is changed, the force needed for a deflection of <2> is <3>. This does not match the fixed force of <4>.",
    "<1> より小さくなりません": "never less than <1>",
    "<1> より大きくなりません": "never more than <1>",
    "<1>をどう変えても、ほかの値に合いません。": "No value of \"<1>\" fits the other values.",
    "<1>、安全率は、<2> で、いつも目標以上です。ちょうど目標になる値は無いので、好きな値に決めてください。":
        "<1>, the safety factors (<2>) always meet the targets. No value gives exactly the target, so choose any value you like.",
    "<1>、安全率 <2> は <3> で、決めた <4> になりません。": "<1>, the safety factor <2> is <3>, not the chosen value of <4>.",
    "材料と繰り返し回数が決まっていると、S を決めれば、S_f も決まります。S が <1> のとき、S_f は <2> なので、決めた <3> にはなりません。繰り返し回数か、どちらかの安全率を、求める値にしてください。":
        "When the material and the number of cycles are fixed, S decides S_f. When S is <1>, S_f is <2>, not the chosen value of <3>. Solve for the number of cycles or for one of the safety factors.",
    "<1>、安全率は、<2> にしかならず、目標（<3>）に届きません。": "<1>, the safety factors are only <2>, and the targets (<3>) are not met.",
    "<1>が <2> くらいのときしか、ほかの値に合いません。そのとき": "\"<1>\" fits the other values only at about <2>. There",
    "<1>を <2> から <3> まで変えても": "Even if \"<1>\" is changed from <2> to <3>",
    "### こうすると、計算できます": "### Combinations that work",
    "「求める」を1つ付け替えるだけでは、計算できません。安全率に「求める」を付けて、ほかの「求める」を減らしてみてください。": "Moving one \"Solve\" is not enough. Check \"Solve\" for the safety factors, and uncheck it for some of the other values.",
    "| 「求める」の付け替え | 答え |": "| Move \"Solve\" | Answer |",
    "| <1> → <2> | <3> |": "| <1> → <2> | <3> |",

    # 直し方（app.py と formulas.py）
    "### 変えてよい範囲（どれか1つを変えるとき）": "### Allowable range (when changing only one of these)",
    "### 直し方（どれか1つを変える）": "### How to fix it (change one of these)",
    "| 変える所 | 1割増やすと": "| Change | Effect of",
    "安全率は | 目標を満たす値 | そのときの <1> |": "+10% | To meet targets | <1> then |",
    "| <1> | <2> | **<3> 以上** | <4> |": "| <1> | <2> | **<3> or more** | <4> |",
    "| <1> | <2> | **<3> 以下** | <4> |": "| <1> | <2> | **<3> or less** | <4> |",
    "たわみ": "Deflection",
    "変わらない": "No change",
    "1つだけを変えても、目標は満たせません。2つ以上を変えるか、材料を替えてください。": "Changing only one value cannot meet the targets. Change two or more, or choose another material.",

    # 強くする向きと、その理由（advice.py と formulas.py）
    "たわみが決まっているときは、ゆるやかに曲がる、長くて薄い梁ほど、壊れにくくなります。":
        "When the deflection is fixed, a long and thin beam is stronger, because it bends gently.",
    "力が決まっているときは、曲がりにくい、短くて厚い梁ほど、壊れにくくなります。":
        "When the force is fixed, a short and thick beam is stronger, because it is stiff.",
    "力とたわみの両方が決まっているので、1つの値を変えると、<1>も一緒に変わります。":
        "Both the force and the deflection are fixed, so when one value changes, this also changes: <1>.",
    '1 から 4 の式をまとめると、2つの安全率は、この分数に比例します。<span class="stronger">上の値</span>は、増やすと強くなり、<span class="weaker">下の値</span>は、増やすと弱くなります。':
        'Steps 1 to 4 combine into this: both safety factors are proportional to this fraction. Increasing a value on the <span class="stronger">top</span> makes the beam stronger. Increasing one on the <span class="weaker">bottom</span> makes it weaker.',
    "$Z$ は断面係数で、断面が厚いほど大きくなります。": "$Z$ is the section modulus. It is larger for a thicker section.",
    "$e$ は、中立軸から遠い方の端までの距離で、断面が薄いほど小さくなります。": "$e$ is the distance from the neutral axis to the far edge. It is smaller for a thinner section.",

    # 計算の式の、説明と、式の名前（formulas.py）
    "次の<1>本の式を、全部同時に満たす値を求めています（連立方程式）。分からない値は、「求める」を付けた<2>個（青い記号の <3>）と、途中の値の<4>個（<5>）です。":
        "The <1> equations below are solved together (simultaneous equations). The unknowns are the <2> values checked \"Solve\" (blue symbols: <3>) and <4> intermediate values (<5>).",
    "<1>式と同じ数なので、答えが決まります。": "<1> There are as many unknowns as equations, so there is one answer.",
    "<1>式より1個多いので、「2つの安全率のうち、厳しい方を、ちょうど目標にする」という条件も使っています。": "<1> There is one more unknown than equations, so one more condition is used: the stricter safety factor is set exactly to its target.",
    "<1>式と同じ数ではないので、答えが決まりません。": "<1> The number of unknowns does not match the number of equations, so there is no answer.",
    "S-N曲線の式": "S-N curve",
    "修正グッドマンの式": "Modified Goodman equation",
    "反対側にも力をかけるとき、N 回で壊れる応力（a、b は材料の欄の値）": "Stress that breaks it in N cycles when pushed both ways (a and b: see Material)",
    "上の値を、選んだ力のかけ方に合わせて直した、N 回で壊れる応力": "The value above, adjusted for the way the force is applied",

    # グラフを選ぶボタンと、見方（app.py）
    "グラフ": "Graphs",
    "寸法を変えると": "Change a dimension",
    "くり返しに耐えるか": "Does it last?",
    "何回で壊れるか": "Cycles to failure",
    "力のかかり方": "Forces",
    "計算の式": "Formulas",
    "計算した値": "All values",
    "寸法を1つだけ変えると、安全率がどう変わるかを見ます。**灰色の縦の線が、今の寸法**です。": "Shows how the safety factors change when only one dimension changes. **The gray vertical line is the current size.**",
    "**橙の丸（この梁）が、薄い青の範囲の中**にあれば、決めた回数までくり返しても、壊れません。": "**If the orange dot (this beam) is inside the light blue area**, the beam lasts for the number of cycles you entered.",
    "青い線は、その回数で壊れる境目です。**橙の丸（この梁）が、青い線より下**にあれば、決めた回数までくり返しても、壊れません。": "The blue line is the breaking limit at each number of cycles. **If the orange dot (this beam) is below the blue line**, the beam lasts for the number of cycles you entered.",
    "梁のどこに、大きな力がかかるかを見ます。**橙の点の所が、一番強く曲げられる所**です。": "Shows where the beam is loaded most. **The orange dot is where it is bent most strongly.**",
    "「<1>」は、ほかの欄の数字に合わせて決まるので、変えられません。ほかの所を選んでください。": "\"<1>\" is decided by the other numbers, so it cannot be changed here. Choose another one.",
    "計算の途中の値も含めた、全部の値です。": "All the values, including the intermediate ones.",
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

    # いろいろな文の一部になる、短い形（長い文に先に合わないように、最後に置く）
    "<1> から <2>": "<1> to <2>",
    "<1>、<2>": "<1>, <2>",
    "<1> が <2>": "<1> = <2>",                                           # 例：S が 2.07
    "<1> は <2> 以上": "<1>: <2> or more",                               # 例：S は 2 以上
    "- <1>": "- <1>",
    "「<1>」": "\"<1>\"",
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
