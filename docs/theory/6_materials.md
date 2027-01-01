# 6. 材料の値

プログラムには、材料の値として、弾性率 $E$ [MPa]、引張強さ $\sigma_B$ [MPa]、S-N曲線の係数 $a$ [-]、 $b$ [-]を書く。弾性率と引張強さは、使う材料の資料から求める。この章では、S-N曲線の係数（[5.2節](5_fatigue.md#52-s-n曲線を式で表す)）について、代表的な材料の値、試験データからの求め方と、片振り用と両振り用に分ける理由を示す。使う材料の資料が手元に無いときのために、弾性率と引張強さの目安も示す（[6.4節](#64-弾性率と引張強さの目安)）。

## 6.1 代表的な材料の、S-N曲線の係数

代表的な材料の係数を、下の表に示す。同じ材料でも、係数は片振り用と両振り用で違うので、力のかかり方に合わせて選ぶ。 `fatigue_one_way` には片振り用の値を、 `fatigue_two_way` には両振り用の値を書く。2つに分ける理由は、[6.3節](#63-片振り用と両振り用の係数を分ける理由)で説明する。

係数は、公表されている疲労試験の値に、[6.2節](#62-試験データから係数を求める)の方法で直線を当てはめて求め、切りのよい値に丸めた。鉄鋼の係数は、引張強さから疲労強度を推定する式（ $\sigma_f' = 1.5\sigma_B$ 、 $b = 0.087$ ）を換算した値である。

表：代表的な材料の、S-N曲線の係数。 $\sigma_B$ は試験に使われた材料の引張強さ（ポリアセタールとポリアミド66は引張降伏応力）を表す。かっこの中の値は、その力のかかり方の試験の値が見つからなかったので、もう一方の値で代用したもの。試験の回数は、片振りと両振りの両方の試験がある材料では、両方に共通する範囲を表す。ポリアミド66は、湿度50 [%]で調湿した状態の値。

| 材料 | $\sigma_B$ [MPa] | 片振り用 $a$ [-] | 片振り用 $b$ [-] | 両振り用 $a$ [-] | 両振り用 $b$ [-] | 試験の回数 [回] | 参考資料 |
| :-- | --: | --: | --: | --: | --: | --: | :-- |
| ABS樹脂 | 39〜43 | 1.9 | 0.15 | （1.9） | （0.15） | 1000〜80万 | 2 |
| PC/ABS樹脂 | 46、50 | 5 | 0.3 | 4.2 | 0.26 | 8000〜100万 | 3、4 |
| ポリプロピレン | 19、25 | 1.2 | 0.07 | 1.2 | 0.06 | 1000〜100万 | 3、12 |
| ポリアセタール | 72 | 0.9 | 0.05 | 0.9 | 0.05 | 1万〜1000万 | 5、6 |
| ポリアミド66 | 55 | （0.7） | （0.04） | 0.7 | 0.04 | 1万〜100万 | 5、7 |
| ステンレス鋼 SUS430 | 406〜519 | 3.5 | 0.11 | 1.1 | 0.04 | 20万〜1000万 | 16〜18 |
| ステンレス鋼 SUS304L（板） | 585 | （0.88） | （0.077） | 0.88 | 0.077 | 1万〜20万 | 14 |
| ステンレス鋼 SUS304L（冷間引抜き棒） | 691 | 1.8 | 0.082 | 0.9 | 0.053 | 5000〜200万 | 13 |
| アルミニウム合金 A5052-H34（板） | 240 | （1.4） | （0.07） | 1.4 | 0.07 | 1万〜400万 | 19 |
| アルミニウム合金 A6063-T6、A6005C-T5 | 243〜298 | 10 | 0.23 | 2.5 | 0.13 | 6万〜200万 | 20、21 |
| アルミニウム合金 A6061-T6 | 310 | 4.8 | 0.16 | 1.8 | 0.1 | 10万〜1000万 | 15 |
| 鉄鋼 | - | （1.41） | （0.087） | 1.41 | 0.087 | 推定式 | 8 |

次の図に、表の材料のうち、ABS樹脂、PC/ABS樹脂、ポリプロピレン、SUS430、A5052-H34、A6063-T6とA6005C-T5のS-N曲線を示す。縦軸は、ちょうど $N$ 回で壊れるときの最大応力 $\sigma_N$ [MPa]（[5.6節](5_fatigue.md#56-一発破壊と疲労破壊の関係)）を、引張強さ $\sigma_B$ で割った値である。片振りで100万回繰り返す場合、SUS430は引張強さの0.87倍、ポリプロピレンとA6005C-T5は約0.6倍の応力で壊れる。これに対して、ABS樹脂は0.39倍、PC/ABS樹脂は0.15倍の応力で壊れる。引張強さが同じくらいのABS樹脂とPC/ABS樹脂でも、100万回で壊れる応力には2倍以上の差がある。

<img src="../figures/sn_curve.png" width="640" alt="代表的な材料のS-N曲線">

図：代表的な材料のS-N曲線。点は公表されている試験の値、線は表の係数で計算した値、数字は100万回での値を表す。応力比（[6.2節](#62-試験データから係数を求める)）が0.1の試験の値は、片振り（応力比が0）の値に直した。A5052-H34の点は、資料の図の曲線から読み取った値である。

表の係数は、次の点に注意して使う。

- 係数は引張強さとの比で決めているので、同じ種類の材料なら、使う銘柄の引張強さと組み合わせて目安にできる。ただし銘柄による差があり、計算した応力と試験の値には、ABS樹脂の3銘柄では最大で約15 [%]、PC/ABS樹脂の両振りでは最大で約25 [%]の差があった。使う銘柄が決まったら、材料メーカーの試験データから求め直す。
- 表に書いた回数の範囲で使う。PC/ABS樹脂や、A6005C-T5の片振り用のように、傾き $b$ が大きい係数を、範囲の外まで延ばすと、誤差が大きくなる。
- 温度が上がると、疲労強度は下がる。参考資料5のポリアセタールの例では、100万回に対する疲労強度が、66 [℃]では23 [℃]の約6割になっている。

樹脂では、次の点にも注意する。

- ABS樹脂の係数は、試験片を引っ張る試験から求めた。別に、ABS樹脂3銘柄を曲げた試験（参考資料11の、片振りの3点曲げ）では、壊れたときの最大応力が、表の係数で計算した値の1.2倍から1.6倍あった。そのため、梁のように曲げて使う場合は、安全側の計算になると考えられる。
- ポリカーボネートは、資料による差が大きく、1組の係数に決められなかったので、表に載せていない。例えば疲労強度を、100万回で14.9 [MPa]とする資料（参考資料9）と、もっと少ない回数から8.3 [MPa]で一定になるとする資料（参考資料10）がある。参考資料9では、繰り返し荷重や振動荷重に対する実用許容応力を6.9 [MPa]としている。

金属では、次の点にも注意する。

- 軟らかいステンレス鋼を片振りで使う場合は、疲労で壊れる応力より、耐力（元に戻る限界）の方が小さいことが多い。例えば、SUS430の片振りの試験では、100万回で壊れる最大応力が約395 [MPa]で、耐力は259 [MPa]だった（参考資料16）。疲労破壊に対する安全率に余裕があっても、一発破壊に対する安全率 $S$ を、[4.5節](4_strength.md#45-元に戻る限界と安全率の目標)の表の目標以上にする。
- 表の係数は、主に、切欠きや傷の無い試験片の値である。板を切断したままの縁や、傷のある所からは、もっと低い応力で壊れることがある。例えば、A5083-H111（A5052と同じ、マグネシウムを加えた合金）の板をウォータージェットで切り出した試験片は、片振りの約60万回で、引張強さの0.46倍の応力で、縁から壊れた（参考資料24）。これは、表のA5052-H34の係数で計算した0.73倍より、4割近く低い。
- ステンレス鋼の強さは、加工の状態で大きく変わる。SUS304Lの冷間引抜き棒は、常温で引き抜いて細くするときに硬くなっていて、板はそれより軟らかい。軟らかい材料に、冷間引抜き棒の係数を使うと、危険側の計算になる。なお、SUS304Lは、SUS304の炭素を少なくした鋼種である。
- SUS430の係数は、SUS430と、成分の近い2つの鋼種の試験から求めた。A6063-T6とA6005C-T5は、押出形材によく使われる合金で、片振り用の係数は、A6005C-T5だけの試験から求めた。A6063-T6の片振りの試験（参考資料23）には引張強さが書かれていないが、両振りの試験と同じ243 [MPa]として計算すると、試験の値との差は約6 [%]以内だった。

表に無い材料の係数も、[6.2節](#62-試験データから係数を求める)の方法で求められる。例えば、NITE（製品評価技術基盤機構）の高分子破壊データベースには、ABS樹脂とポリプロピレンの疲労試験のデータが公開されている（参考資料11）。

## 6.2 試験データから係数を求める

係数 $a$ 、 $b$ は、材料メーカーの技術資料や論文にあるS-N曲線から求められる。曲線の上の2点を読み取り、次の順に計算する。

まず、試験の条件を確かめる。応力のかけ方は、最小応力と最大応力の比 $R$ [-]で書かれていることが多い。

$$
R = \frac{\sigma_{min}}{\sigma_{max}}
$$

$R$ を応力比といい、 $R = -1$ が両振り、 $R = 0$ が片振りになる。また、縦軸が応力振幅 $\sigma_a$ ではなく、最大応力 $\sigma_{max}$ で書かれていることもある。その場合は、 $\sigma_{min} = R\sigma_{max}$ を応力振幅と平均応力の定義式に代入して、次のように換算する。

$$
\sigma_a = \frac{\sigma_{max} - \sigma_{min}}{2} = \frac{\sigma_{max} - R\sigma_{max}}{2} = \frac{(1 - R)\sigma_{max}}{2}
$$

$$
\sigma_m = \frac{\sigma_{max} + \sigma_{min}}{2} = \frac{\sigma_{max} + R\sigma_{max}}{2} = \frac{(1 + R)\sigma_{max}}{2}
$$

次に、両振りの疲労強度 $\sigma_w$ に直す。読み取った点は、ちょうど $N$ 回で壊れる条件なので、[5.3節](5_fatigue.md#53-平均応力の影響を考える)の式 $\sigma_a/\sigma_w + \sigma_m/\sigma_B = 1$ を満たす。第2項を右辺に移すと $\sigma_a/\sigma_w = 1 - \sigma_m/\sigma_B$ となり、これを $\sigma_w$ について解くと、次式になる。

$$
\sigma_w = \frac{\sigma_a}{1 - \sigma_m/\sigma_B}
$$

両振りの試験なら $\sigma_m = 0$ なので、 $\sigma_w = \sigma_a$ となり、直す必要は無い。

最後に、2点の回数を $N_1$ 、 $N_2$ 、両振りに直した疲労強度を $\sigma_{w1}$ 、 $\sigma_{w2}$ として、係数を求める。S-N曲線を表す直線の式 $\log\sigma_w = \log(a\sigma_B) - b\log N$ が、どちらの点でも成り立つので、

$$
\log\sigma_{w1} = \log(a\sigma_B) - b\log N_1
$$

$$
\log\sigma_{w2} = \log(a\sigma_B) - b\log N_2
$$

となる。上の式から下の式を引くと、 $\log(a\sigma_B)$ が消えて、

$$
\log\sigma_{w1} - \log\sigma_{w2} = b(\log N_2 - \log N_1)
$$

となるので、直線の傾きの大きさ $b$ が求まる。

$$
b = \frac{\log\sigma_{w1} - \log\sigma_{w2}}{\log N_2 - \log N_1}
$$

$b$ が決まれば、1つ目の点の $\sigma_{w1} = a\sigma_B/N_1^b$ を $a$ について解いて、

$$
a = \frac{\sigma_{w1}N_1^b}{\sigma_B}
$$

と求まる。点が3つ以上ある場合は、対数を取った値に、最小二乗法で直線を当てはめる。

論文などでは、バスキンの式が次の形で書かれ、係数の値が載っていることもある。

$$
\sigma_a = \sigma_f'(2N)^{-b}
$$

$\sigma_f'$ [MPa]は疲労強度係数という。 $2N$ は応力の向きが変わる回数で、1回の繰り返しの間に2回変わるので、 $N$ の2倍になる（資料によっては、マイナスを含めた値が $b$ として載っている）。 $(2N)^{-b} = 2^{-b}/N^b$ なので、 $\sigma_w = a\sigma_B/N^b$ と比べると、 $a\sigma_B = 2^{-b}\sigma_f'$ である。したがって、次のように換算できる。

$$
a = \frac{2^{-b}\sigma_f'}{\sigma_B}
$$

なお、片振り用の係数は片振り（または片振りに近い応力比）の試験から、両振り用の係数は両振りの試験から求める。その理由を、次の節で説明する。

## 6.3 片振り用と両振り用の係数を分ける理由

両振りの試験の値があれば、式の上では、片振りの場合も計算できる。ちょうど $N$ 回で壊れるときは、[5.3節](5_fatigue.md#53-平均応力の影響を考える)の式 $\sigma_a/\sigma_w + \sigma_m/\sigma_B = 1$ が成り立つ。片振りでは、平均応力 $\sigma_m$ が応力振幅 $\sigma_a$ と同じ大きさになるので、 $\sigma_m = \sigma_a$ を代入すると、

$$
\frac{\sigma_a}{\sigma_w} + \frac{\sigma_a}{\sigma_B} = \frac{\sigma_a(\sigma_B + \sigma_w)}{\sigma_w\sigma_B} = 1
$$

となる。これを $\sigma_a$ について解くと、両振りの疲労強度 $\sigma_w$ と引張強さ $\sigma_B$ だけから、片振りで壊れる応力振幅が求まる。

$$
\sigma_a = \frac{\sigma_w\sigma_B}{\sigma_w + \sigma_B}
$$

ただし、この式のもとになっている修正グッドマン線図は、両振りの疲労強度と引張強さの2点を、直線で結んだ近似である。実際に壊れる条件が、2点の間でもこの直線に合うとは限らない。そこで、両振りと片振りの両方が試験されている材料について、両振りの値から計算した片振りの値と、実際の片振りの試験の値を比べる（下の表）。

表：100万回で壊れる片振りの応力振幅 $\sigma_a$ の、計算した値と試験の値

| 材料 | 引張強さ $\sigma_B$ [MPa] | 両振りの試験 $\sigma_w$ [MPa] | 片振りの計算 $\sigma_a$ [MPa] | 片振りの試験 $\sigma_a$ [MPa] | 計算 / 試験 [-] |
| :-- | --: | --: | --: | --: | --: |
| PC/ABS樹脂 | 50 | 5.76 | 5.16 | 3.78 | 1.37 |
| ポリプロピレン | 24.7 | 13.1 | 7.94 | 7.26 | 1.09 |
| SUS430 | 449 | 280 | 159 | 178 | 0.89 |
| SUS304L（冷間引抜き棒） | 691 | 299 | 196 | 234 | 0.84 |
| A6005C-T5（床版用の形材） | 271 | 107 | 72.4 | 74.5 | 0.97 |
| A6005C-T5（平板の形材） | 298 | 124 | 82.2 | 87.7 | 0.94 |
| A6061-T6 | 310 | 138 | 95.6 | 107 | 0.89 |

ポリプロピレン、SUS430、SUS304L、A6005C-T5の片振りの試験は、応力比が $R = 0.1$ である。そこで、計算でも、 $\sigma_m = \sigma_a$ の代わりに、 $\sigma_a = (1 - R)\sigma_{max}/2$ と $\sigma_m = (1 + R)\sigma_{max}/2$ から求まる $\sigma_m = \sigma_a(1 + R)/(1 - R) \approx 1.22\sigma_a$ を代入した。また、SUS430は、両振りと片振りで、試験した材料が違う。そのため、両振りの値には、両振りの試験で求めた引張強さとの比0.623に、片振りの材料の引張強さ449 [MPa]を掛けた値を使った。

計算した値が試験の値より大きいと、実際には壊れる応力を、壊れないと判断してしまうので、危険側になる。PC/ABS樹脂では約4割、ポリプロピレンでは約1割、危険側にずれている。反対に、表の金属では、計算した値の方が小さい（差は3 [%]から約2割）ので、安全側になる。ポリアセタールも、計算した値の方が3から9 [%]小さく、安全側だった（参考資料5）。

<img src="../figures/goodman_check.png" width="540" alt="修正グッドマンの直線と、片振りの試験の値">

図：修正グッドマンの直線と、片振りの試験の値（100万回）。原点から直線までの距離を、原点から点までの距離で割ると、上の表の「計算 / 試験」になる（点線は、原点から点へ向かう線の例）。

このずれを避けるために、[6.1節](#61-代表的な材料のs-n曲線の係数)の表では、係数を片振り用と両振り用に分けた。片振り用の係数は、片振りの試験の値を、[6.2節](#62-試験データから係数を求める)の式 $\sigma_w = \sigma_a/(1 - \sigma_m/\sigma_B)$ で両振りの値に直してから求めている。プログラムは、片振りの安全率を計算するときに、同じ式を逆向きに使う。そのため、修正グッドマンの直線が材料に合っていなくても、直すときのずれと計算するときのずれが打ち消し合い、結果は片振りの試験の値に合う。

PC/ABS樹脂の、100万回の値で確かめる。片振りの試験では、 $\sigma_a = \sigma_m = 3.78$ [MPa]で壊れた。これを両振りの値に直すと、

$$
\sigma_w = \frac{\sigma_a}{1 - \sigma_m/\sigma_B} = \frac{3.78}{1 - 3.78/50} \approx 4.09\ \text{[MPa]}
$$

となる。この値から、片振りで壊れる応力振幅を計算すると、

$$
\sigma_a = \frac{\sigma_w\sigma_B}{\sigma_w + \sigma_B} = \frac{4.09\times 50}{4.09 + 50} \approx 3.78\ \text{[MPa]}
$$

となり、片振りの試験の値に戻る。途中で求めた4.09 [MPa]は、両振りの試験の値の5.76 [MPa]とは違う。つまり、片振り用の係数で計算した疲労強度 $\sigma_w$ は、片振りの計算を試験に合わせるための値で、両振りの実際の強さではない。

両振りと片振りの、どちらか一方の試験の値しか無い材料では、もう一方の係数で代用することになる（[6.1節](#61-代表的な材料のs-n曲線の係数)の表の、かっこの中の値）。両方の値がある材料で、わざと反対の係数を使ってみると、下の表のようにずれる。

表：反対の係数を使ったときの、100万回で壊れる応力のずれ

| 係数の使い方 | 樹脂（PC/ABS樹脂、ポリプロピレン） | 金属（SUS430、SUS304Lの冷間引抜き棒、A6063-T6とA6005C-T5、A6061-T6） |
| :-- | :-- | :-- |
| 両振り用の係数を、片振りに使う | 1割から4割大きい（危険側） | 最大で約2割小さい（安全側） |
| 片振り用の係数を、両振りに使う | 1割から3割小さい（安全側） | 最大で約3割大きい（危険側） |

この結果から、代用した係数は、次のように考えて使う。

- ABS樹脂は、片振りの値だけがある。参考資料3には、ABS樹脂でもPC/ABS樹脂と同じような結果になったと書かれている（値は載っていない）。そのため、片振り用の係数を両振りに使うと、安全側になると考えられる。
- ポリアミド66は、両振りの値だけがある。樹脂では、片振りに使うと危険側になることがあるので、安全率に余裕を見る。
- SUS304Lの板、A5052-H34、鉄鋼は、両振りの値だけがある。金属なので、片振りに使うと、安全側になると考えられる。A5052に成分の近いA5754-H111の片振りの試験（参考資料22）でも、壊れたときの最大応力は、A5052-H34の係数で計算した値の1.1倍から1.2倍だった。

なお、樹脂では、修正グッドマンの式より、ウォーカー（Walker）の式の方がよく合うという報告がある（参考資料3、12）。このプログラムでは、計算式を増やさずに済むように、係数を2つに分けている。

## 6.4 弾性率と引張強さの目安

弾性率 $E$ と引張強さ $\sigma_B$ は、使う銘柄の資料の値を使う。資料が手元に無いときや、材料を選んでいる途中では、下の表の値を目安にする。公表されている資料の値を、切りのよい値に丸めたもので、温度は室温である。

表：代表的な材料の、弾性率と引張強さの目安（樹脂の $\sigma_B$ は、引張降伏応力か引張強さ）

| 材料 | 弾性率 $E$ [MPa] | 引張強さ $\sigma_B$ [MPa] | 値の決め方 | 参考資料 |
| :-- | --: | --: | :-- | :-- |
| ABS樹脂 | 2300 | 45 | 一般的な射出成形用の銘柄の値 | 25 |
| PC/ABS樹脂 | 2400 | 46 | 疲労試験と同じ材料の値 | 4 |
| ポリプロピレン（PP） | 1500 | 25 | 疲労試験と同じ材料の値 | 12 |
| ポリアセタール（POM） | 3200 | 72 | 一般的な銘柄（ホモポリマー）の値 | 6 |
| ポリアミド66（ナイロン66） | 1400 | 55 | 湿度50 [%]で調湿した状態の値 | 7 |
| ステンレス鋼 SUS430 | 200000 | 450 | $\sigma_B$ は、片振りの疲労試験と同じ材料の値 | $E$ ：26、 $\sigma_B$ ：16 |
| ステンレス鋼 SUS304L（板） | 196000 | 585 | 疲労試験と同じ材料の値 | 14 |
| ステンレス鋼 SUS304L（冷間引抜き棒） | 192000 | 691 | 疲労試験と同じ材料の値 | 13 |
| アルミニウム合金 A5052-H34（板） | 70000 | 240 | $\sigma_B$ は、疲労試験と同じ材料の値 | $E$ ：27、 $\sigma_B$ ：19 |
| アルミニウム合金 A6063-T6、A6005C-T5 | 70000 | 243 | A6063-T6の、疲労試験と同じ材料の値 | 20 |
| アルミニウム合金 A6061-T6 | 68000 | 310 | $\sigma_B$ は、疲労試験と同じ材料の値 | 15 |
| 鉄鋼 SS400 | 206000 | 400 | $E$ は構造用の鋼の値、 $\sigma_B$ は規格の下限の値 | $E$ ：20、 $\sigma_B$ ：30 |

操作画面で材料を選ぶと、この表の値と、[6.1節](#61-代表的な材料のs-n曲線の係数)の係数、[4.5節](4_strength.md#45-元に戻る限界と安全率の目標)の安全率の目標が、欄に入る。値は、プログラムの `tawami/materials.py` にまとめてある。

表の値は、次の点に注意して使う。

- 使う銘柄が決まったら、その資料の値に直す。同じ種類の材料でも、銘柄や、ガラス繊維などの混ぜものによって、値は大きく変わる。
- 樹脂の弾性率と引張強さは、温度が上がると小さくなる。ポリアミド（ナイロン）は、湿気を吸っても小さくなるので、乾いた状態ではなく、調湿した状態の値を使う。
- ステンレス鋼とアルミニウム合金の引張強さは、「H34」や「T6」のような、加工や熱処理の状態で変わる。

## 参考資料

S-N曲線の係数のうち、図から読み取った値で求めたものは、読み取りの誤差を含む。

1. 旭化成 エンプラ総合情報サイト「疲労とクリープ」 <https://www.asahi-kasei-plastics.com/knowledge-cae/plastics-cae11/>
2. TA Instruments, "Mechanical Testing as a Methodology for Resin Selection", EF039 <https://www.tainstruments.com/pdf/literature/EF039.pdf>（ABS樹脂3銘柄。引張、 $R = 0.1$ 、5 [Hz]。図3から読み取った。図の縦軸は[MPa]と書かれているが、同じ資料の引張強さと合わないので、[psi]とみなして換算した）
3. Z. Lu, B. Feng, C. Loh, "Fatigue Behaviour and Mean Stress Effect of Thermoplastic Polymers and Composites", Frattura ed Integrità Strutturale, 12(46), 150-157 (2018) <https://doi.org/10.3221/IGF-ESIS.46.15>（PC/ABS樹脂とポリプロピレン。射出成形した板から切り出した試験片、室温、軸方向の荷重、 $R = -1$ と $R = 0$ 、5 [Hz]。図2と図3から読み取った。平均応力の影響の調査もある）
4. H. Kuleyin, R. Gümrük, "The Effect of Poly (Methyl Methacrylate) Content on Chemical, Thermomechanical, Mechanical, and Fatigue Life Characteristics of Ternary PC/ABS/PMMA Blends", Polymers, 17(14), 1905 (2025) <https://doi.org/10.3390/polym17141905>（PC/ABS樹脂。引張、 $R = 0.1$ 、5 [Hz]。表5と表6の値を使った。弾性率2363 [MPa]、降伏応力33.3 [MPa]、引張強さ46.4 [MPa]は、毎分5 [mm]で引っ張ったときの値）
5. Delrin, "Delrin Solution Series: Fatigue Endurance" (2024) <https://www.delrin.com/wp-content/uploads/2024/07/Delrin-Solutions-Series-Fatigue-Endurance-NA-FNL.pdf>（ポリアセタール（ホモポリマー）とポリアミド66。23 [℃]の曲げ（ASTM D671）。図1と図2から読み取り、両振りとして扱った。図4の片振りの値は、計算と比べるために使った）
6. DuPont, "Delrin 500 NC010 Product Information" <https://plasticker.de/docs/recybase/943_1784104962.pdf>（ポリアセタールの引張降伏応力と引張弾性率）
7. DuPont, "Zytel 101L NC010" データシート <https://www.protolabs.com/media/tcebrq5j/zytel-101l.pdf>（ポリアミド66の、調湿した状態の引張降伏応力と引張弾性率）
8. M. Kreithner, A. Niederwanger, R. Lang, "Influence of the Ductility Exponent on the Fatigue of Structural Steels", Metals, 13(4), 759 (2023) <https://doi.org/10.3390/met13040759>（鉄鋼の推定式（BäumelとSeegerのUniform Material Law）。式(9)と式(10)）
9. 三菱エンジニアリングプラスチックス「ユーピロン・ノバレックス 技術資料 物性編」(2009) <https://www.m-ep.co.jp/assets/document/product/pdf/physicality.pdf>（ポリカーボネート。表3・8・1-1と表3・8・5-1）
10. T. Barriere, S. Carbillet, X. Gabrion, S. Holopainen, "Prediction of Short- to Long-Term Cyclic Deformation Behavior and Fatigue Life of Polymers", Polymers, 16(12), 1640 (2024) <https://doi.org/10.3390/polym16121640>（ポリカーボネート。引張、 $R = -1$ ）
11. NITE（製品評価技術基盤機構）「高分子破壊データベース 疲労試験」（NIMS Materials Data Repository） <https://mdr.nims.go.jp/datasets/d5a0a56c-5a1b-481b-8683-492dacb4092a>（ABS樹脂3銘柄の、き裂の無い試験片の3点曲げの値を、計算と比べるために使った。23 [℃]、支点の間隔64 [mm]、幅10 [mm]、厚さ4 [mm]、3 [Hz]と5 [Hz]。公開されている荷重を、曲げ応力に換算した）
12. S. R. Mellott, "Tensile, Creep, and Fatigue Behaviors of Thermoplastics Including Thickness, Mold Flow Direction, Mean Stress, Temperature, and Loading Rate Effects", University of Toledo 修士論文 (2012) <https://etd.ohiolink.edu/acprod/odb_etd/etd/r/1501/10?clear=10&p10_accession_num=toledo1344541288>（ポリプロピレン（充填材の無い耐衝撃グレード）。射出成形した板から切り出した厚さ3.8 [mm]の試験片、室温、軸方向の荷重、 $R = -1$ と $R = 0.1$ 、0.5〜6 [Hz]。表6.2の試験の値と、表6.5の近似式を使った。引張強さ、弾性率、0.2 [%]耐力は、表4.4の、毎分10 [mm]で引っ張ったときの値）
13. G. Meneghetti, M. Ricotta, B. Atzori, "The Specific Heat Loss Combined with the Thermoelastic Effect for an Experimental Analysis of the Mean Stress Influence on Axial Fatigue of Stainless Steel Plain Specimens", Frattura ed Integrità Strutturale, 8(30), 191-200 (2014) <https://doi.org/10.3221/IGF-ESIS.30.25>（SUS304L（AISI 304L）の冷間引抜き棒、直径25 [mm]、弾性率192200 [MPa]、耐力468 [MPa]。軸方向の荷重、 $R = -1$ と $R = 0.1$ 、1〜30 [Hz]。図4の近似式（半分の試験片が壊れる応力）を使った）
14. J. Colin, "Deformation History and Load Sequence Effects on Cumulative Fatigue Damage and Life Predictions", University of Toledo 博士論文 (2009) <https://etd.ohiolink.edu/acprod/odb_etd/etd/r/1501/10?clear=10&p10_accession_num=toledo1260390033>（SUS304L（厚さ30 [mm]の板）、弾性率196 [GPa]、耐力208 [MPa]。軸方向の荷重、 $R = -1$ 。表5.1の値を使った。資料の回数は、応力の向きが変わる回数なので、2で割った）
15. "MIL-HDBK-5J: Metallic Materials and Elements for Aerospace Vehicle Structures", 図3.6.2.2.8 <https://kaspercalc.com/Chapter3.6(aluminum).html>（A6061-T6の引抜き丸棒と圧延した平角棒、耐力276 [MPa]。切欠きの無い直径5.1 [mm]の試験片、室温、軸方向の荷重、約33 [Hz]。 $R = -1$ から $R = 0.5$ までの55本の試験をまとめた近似式 $\log N = 20.68 - 9.84\log\lbrace \sigma_{max}(1 - R)^{0.63} \rbrace$ を使った。この式の応力の単位は[ksi]で、1 [ksi]は6.895 [MPa]。弾性率は、表3.6.2.0(d)の $9.9\times 10^3$ [ksi]）
16. L. B. Godefroid, R. A. Faria, L. C. Cândido, M. E. Pereira, "Fatigue Behavior of Ferritic Stainless Steels Used in Exhaust Systems", Proceedings of COBEM 2005 <https://archive.abcm.org.br/anais/cobem/2005/PDF/COBEM2005-1419.pdf>（SUS430の片振りの値。ニオブを加えた430Eの、厚さ1.56 [mm]の薄板、引張強さ449 [MPa]、耐力259 [MPa]。切欠きの無い試験片、室温、軸方向の荷重、 $R = 0.1$ 、30 [Hz]。図6の近似線から読み取った）
17. M. Hayashi, T. Ando, R. Gonda, K. Kitabatake, J. Arakawa, H. Akebono, A. Sugeta, "Fatigue Limit Diagram for Ferritic Stainless Steels Subjected to Excess Deformation under Fixed Maximum Stress Conditions", Materials Transactions, 65(5), 512-517 (2024) <https://doi.org/10.2320/matertrans.MT-Z2023016>（SUS430の両振りの値。SUS430J1Lに相当するNSSC180、引張強さ519 [MPa]、耐力400 [MPa]。鏡のように磨いた試験片、室温、軸方向の荷重、 $R = -1$ 、1〜20 [Hz]。図6から読み取った）
18. P. T. Iswanto, 西田新一, 服部信祐「ステンレス鋼の疲労特性に及ぼす平均応力の影響」日本機械学会 2005年度年次大会講演論文集(1), 191-192 (2005) <https://www.jstage.jst.go.jp/article/jsmemecjo/2005.1/0/2005.1_191/_pdf>（SUS430の両振りの値。850 [℃]で2時間加熱して炉の中で冷やした材料、引張強さ406 [MPa]、耐力300 [MPa]。中央に深さ0.2 [mm]の浅い切欠きがある、直径5 [mm]の試験片、10 [Hz]。図3から、平均応力が0の値を読み取った）
19. ハードロック工業 ねじ締結技術ナビ「非鉄金属材料の疲労」(2022) <https://navi.hardlock.co.jp/column/%E9%9D%9E%E9%89%84%E9%87%91%E5%B1%9E%E6%9D%90%E6%96%99%E3%81%AE%E7%96%B2%E5%8A%B4/>（A5052P-H34の板、引張強さ240 [MPa]。室温、軸方向の荷重、 $R = -1$ 。図2の曲線から読み取った）
20. T. Tomaszewski, P. Strzelecki, A. Mazurkiewicz, J. Musiał, "Probabilistic Estimation of Fatigue Strength for Axial and Bending Loading in High-Cycle Fatigue", Materials, 13(5), 1148 (2020) <https://doi.org/10.3390/ma13051148>（A6063-T6の両振りの値。直径10 [mm]の引抜き棒、弾性率69556 [MPa]、引張強さ243 [MPa]、耐力201 [MPa]。直径5 [mm]の試験片、軸方向の荷重、 $R = -1$ 。図7から読み取った。鉄鋼の弾性率には、同じ資料にある構造用の鋼S355J2+Cの206060 [MPa]を使った）
21. 萩澤亘保, 大倉一郎「アルミニウム合金A6005C-T5の母材と摩擦撹拌接合部の疲労強度に応力比が与える影響」土木学会論文集A, 65(1), 117-122 (2009) <https://www.jstage.jst.go.jp/article/jsceja/65/1/65_1_117/_pdf>（A6005C-T5の両振りと片振りの、接合していない材料の値。床版（橋の床）用と平板の、厚さ10 [mm]の2種類の押出形材、引張強さ271 [MPa]と298 [MPa]。軸方向の荷重、 $R = -1$ と $R = 0.1$ 。図5から読み取った。6.3節の比較には、表3の近似式を使った）
22. R. De Finis, D. Palumbo, L. M. Serio, L. A. C. De Filippis, U. Galietti, "Correlation between Thermal Behaviour of AA5754-H111 during Fatigue Loading and Fatigue Strength at Fixed Number of Cycles", Materials, 11(5), 719 (2018) <https://doi.org/10.3390/ma11050719>（A5754-H111の片振りの値を、計算と比べるために使った。引張強さ210.7 [MPa]、軸方向の荷重、 $R = 0.1$ 、17 [Hz]。表3の値を使った）
23. Hydro, "Technical datasheet - Extruded products, Alloy EN AW-6063", Rev.4 (2023) <https://www.hydro.com/globalassets/08-about-hydro/hydro-worldwide/austria/nenzing/alloy-data-sheets/hydro-en-aw-6063.pdf>（A6063-T6の片振りの値を、計算と比べるために使った。押出方向に切り出した平らな試験片、20 [℃]、軸方向の荷重、 $R = 0.1$ 、20〜30 [Hz]。2ページの図から読み取った）
24. B. Nečemer, F. Zupanič, T. Vuherer, S. Glodež, "High-Cycle Fatigue Behaviour of the Aluminium Alloy 5083-H111", Materials, 16(7), 2674 (2023) <https://doi.org/10.3390/ma16072674>（A5083-H111の片振りの値を、切断した縁の影響の例として使った。厚さ4 [mm]の板をウォータージェットで切り出した試験片、圧延方向の引張強さ294 [MPa]、22 [℃]、軸方向の荷重、 $R = 0.1$ 、66 [Hz]。表2と表3の値を使った）
25. INEOS Styrolution, "Terluran GP-22" データシート <https://www.albis.com/en/products/download/doc/en/SI/styrolution/TerluranGP22.pdf>（ABS樹脂の弾性率と引張降伏応力。ISO 527、23 [℃]）
26. AK Steel, "Product Data Sheet: 430 Stainless Steel" <https://www.spacematdb.com/spacemat/manudatasheets/430_Data_Sheet.pdf>（SUS430に相当するType 430の弾性率200 [GPa]。引張強さ483 [MPa]、耐力310 [MPa]も代表の値として書かれている）
27. "MIL-HDBK-5J: Metallic Materials and Elements for Aerospace Vehicle Structures", 表3.5.1.0(b1) <https://kaspercalc.com/Chapter3.5(aluminum).html>（A5052-H34の板の、弾性率 $10.1\times 10^3$ [ksi]と、規格の下限の引張強さ34 [ksi]、耐力26 [ksi]。1 [ksi]は6.895 [MPa]。密度は0.097 [lb/in³]で、2685 [kg/m³]にあたる）
28. Delrin, "Delrin Design Guide" <https://www.delrin.com/wp-content/uploads/2023/01/Delrin-Design-Guide-NA-FNL.pdf>（ポリアセタール（ホモポリマー）。引っ張って力を抜くことを繰り返した試験で、35 [MPa]では完全に元に戻ったと書かれている）
29. 製品設計知識「応力-ひずみ曲線～プラスチック製品の強度設計～」 <https://seihin-sekkei.com/plastic-design/stress-strain-curve/>（樹脂で、弾性変形と考えてよいひずみの範囲）
30. 石道鋼板「SS400とは」 <https://www.sekidou-kouhan.com/kouzai-zukan/g/ss400.html>（JIS G 3101に決められたSS400の値。引張強さ400〜510 [MPa]、厚さ16 [mm]以下の降伏点245 [MPa]以上）
31. 国土交通省「建築構造設計基準の資料」（令和3年改定） <https://www.mlit.go.jp/common/001396995.pdf>（官庁の建物の、鉄骨造の梁のたわみの許容値。通常は長さの1/300、片持ち梁では1/250。[棚板の設計例の2節](../examples/shelf.md#2-板厚を決める条件)で、たわみ量の上限の目安に使った）
32. 製品設計知識「ソルベントクラック」 <https://seihin-sekkei.com/plastic-words/solvent-induced-cracking/>（非晶性の樹脂に、力がかかった状態で薬品が付くと、小さい応力で割れること。割れ始めるひずみの代表値は、汎用のABS樹脂で、家庭用洗剤が0.2〜0.7 [%]、グリースが0.7〜0.9 [%]）
33. 製品設計知識「ウェルドライン」 <https://seihin-sekkei.com/plastic-words/weld-line/>（射出成形で、溶けた樹脂が合わさった所の、強さと伸びが下がること）
34. ウィキペディア「安全率」 <https://ja.wikipedia.org/wiki/%E5%AE%89%E5%85%A8%E7%8E%87>（アンウィンの安全率の表。引張強さを基準にした値。4.6節に載せた値は、機械設計を解説するほかの資料の表とも合っていた。鋳鋼の値は、資料によって違うので載せていない）

---

[← 5. 疲労破壊](5_fatigue.md) ｜ [7. 寸法の決め方 →](7_dimensions.md)
