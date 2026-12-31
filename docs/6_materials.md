# 6. 材料の値

プログラムには、材料の値として、弾性率 $E$ [MPa]、引張強さ $\sigma_B$ [MPa]、S-N曲線の係数 $a$ [-]、 $b$ [-]を書く。弾性率と引張強さは、使う材料の資料から求める。この章では、S-N曲線の係数（[5.2節](5_fatigue.md#52-s-n曲線を式で表す)）について、代表的な材料の値と、試験データからの求め方を示す。

## 6.1 代表的な材料の、S-N曲線の係数

代表的な材料の係数を、下の表に示す。樹脂の係数は、公表されている疲労試験の値に、[6.2節](#62-試験データから係数を求める)の方法で直線を当てはめて求め、切りのよい値に丸めた。鉄鋼の係数は、引張強さから疲労強度を推定する式（ $\sigma_f' = 1.5\sigma_B$ 、 $b = 0.087$ ）を換算した値である。

表：代表的な材料の、S-N曲線の係数。 $\sigma_B$ は試験に使われた材料の引張強さ（ポリアセタールとポリアミド66は引張降伏応力）、 $\sigma_w/\sigma_B$ は100万回に対する疲労強度と引張強さの比を表す。ポリアミド66は、湿度50 [%]で調湿した状態の値。

| 材料 | $\sigma_B$ [MPa] | $a$ [-] | $b$ [-] | $\sigma_w/\sigma_B$ [-] | 試験の回数 | 参考資料 |
| :-- | --: | --: | --: | --: | --: | :-- |
| ABS樹脂 | 39〜43 | 1.9 | 0.15 | 0.24 | 1000〜80万回 | 2 |
| PC/ABS樹脂 | 46、50 | 5 | 0.3 | 0.08 | 8000〜100万回 | 3、4 |
| ポリアセタール | 72 | 0.9 | 0.05 | 0.45 | 1万〜1000万回 | 5、6 |
| ポリアミド66 | 55 | 0.7 | 0.04 | 0.40 | 1万〜100万回 | 5、7 |
| 鉄鋼 | - | 1.41 | 0.087 | 0.42 | 推定式 | 8 |

次の図に、3つの樹脂のS-N曲線を示す。100万回に対する疲労強度は、ポリアセタールでは引張強さの0.45倍あるが、ABS樹脂では0.24倍、PC/ABS樹脂では0.08倍しかない。引張強さが同じくらいのABS樹脂とPC/ABS樹脂でも、100万回に対する疲労強度には2倍以上の差がある。

<img src="figures/sn_curve.png" width="540" alt="樹脂のS-N曲線">

図：樹脂のS-N曲線。縦軸は、両振りの疲労強度 $\sigma_w$ を引張強さ $\sigma_B$ で割った値。点は公表されている試験の値（両振りの値に直したもの）、線は表の係数で計算した値、数字は100万回での値を表す。

表の係数は、次の点に注意して使う。

- 係数は引張強さとの比で決めているので、同じ種類の材料なら、使う銘柄の引張強さと組み合わせて目安にできる。ただし銘柄による差があり、ABS樹脂の3銘柄では、計算した応力と試験の値に最大で約15 [%]の差があった。使う銘柄が決まったら、材料メーカーの試験データから求め直す。
- 表に書いた回数の範囲で使う。PC/ABS樹脂のように傾き $b$ が大きい材料を、範囲の外まで延ばすと、誤差が大きくなる。
- 温度が上がると、疲労強度は下がる。参考資料5のポリアセタールの例では、100万回に対する疲労強度が、66 [℃]では23 [℃]の約6割になっている。
- 修正グッドマン線図が合う材料と、合わない材料がある。ポリアセタールでは、両振りの値から求めた係数で片振りの応力を計算すると、実際の試験の値より3から9 [%]低く、安全側だった。PC/ABS樹脂では、同じように計算すると、実際の試験の値より約3割高く、危険側になった。そこで、PC/ABS樹脂の係数は、片振りに近い試験の値だけから求めた。
- ポリカーボネートは、資料による差が大きく、1組の係数に決められなかったので、表に載せていない。例えば疲労強度を、100万回で14.9 [MPa]とする資料（参考資料9）と、もっと少ない回数から8.3 [MPa]で一定になるとする資料（参考資料10）がある。参考資料9では、繰り返し荷重や振動荷重に対する実用許容応力を6.9 [MPa]としている。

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

なお、片振りの部品を計算するときは、なるべく片振りに近い試験のデータを選ぶとよい。両振りに直すときと、部品の安全率を計算するときに同じ式を使うので、修正グッドマン線図がその材料に合わない場合でも、影響がほとんど残らないからである。同じように、両振りの部品を計算するときは、両振りの試験のデータを選ぶ。[6.1節](#61-代表的な材料のs-n曲線の係数)の表のうち、ABS樹脂とPC/ABS樹脂の係数は、片振りに近い試験の値を両振りに直して求めたので、両振りの部品では誤差が大きくなることがある。

## 参考資料

S-N曲線の係数のうち、図から読み取った値で求めたものは、読み取りの誤差を含む。

1. 旭化成 エンプラ総合情報サイト「疲労とクリープ」 <https://www.asahi-kasei-plastics.com/knowledge-cae/plastics-cae11/>
2. TA Instruments, "Mechanical Testing as a Methodology for Resin Selection", EF039 <https://www.tainstruments.com/pdf/literature/EF039.pdf>（ABS樹脂3銘柄。引張、 $R = 0.1$ 、5 [Hz]。図3から読み取った。図の縦軸は[MPa]と書かれているが、同じ資料の引張強さと合わないので、[psi]とみなして換算した）
3. Z. Lu, B. Feng, C. Loh, "Fatigue Behaviour and Mean Stress Effect of Thermoplastic Polymers and Composites", Frattura ed Integrità Strutturale, 12(46), 150-157 (2018) <https://doi.org/10.3221/IGF-ESIS.46.15>（PC/ABS樹脂。引張、 $R = 0$ 、5 [Hz]。図2から読み取った。平均応力の影響の調査もある）
4. H. Kuleyin, R. Gümrük, "The Effect of Poly (Methyl Methacrylate) Content on Chemical, Thermomechanical, Mechanical, and Fatigue Life Characteristics of Ternary PC/ABS/PMMA Blends", Polymers, 17(14), 1905 (2025) <https://doi.org/10.3390/polym17141905>（PC/ABS樹脂。引張、 $R = 0.1$ 、5 [Hz]。表5と表6の値を使った）
5. Delrin, "Delrin Solution Series: Fatigue Endurance" (2024) <https://www.delrin.com/wp-content/uploads/2024/07/Delrin-Solutions-Series-Fatigue-Endurance-NA-FNL.pdf>（ポリアセタール（ホモポリマー）とポリアミド66。23 [℃]の曲げ（ASTM D671）。図1と図2から読み取り、両振りとして扱った。図4の片振りの値は、計算と比べるために使った）
6. DuPont, "Delrin 500 NC010 Product Information" <https://plasticker.de/docs/recybase/943_1784104962.pdf>（ポリアセタールの引張降伏応力と引張弾性率）
7. DuPont, "Zytel 101L NC010" データシート <https://www.protolabs.com/media/tcebrq5j/zytel-101l.pdf>（ポリアミド66の、調湿した状態の引張降伏応力）
8. M. Kreithner, A. Niederwanger, R. Lang, "Influence of the Ductility Exponent on the Fatigue of Structural Steels", Metals, 13(4), 759 (2023) <https://doi.org/10.3390/met13040759>（鉄鋼の推定式（BäumelとSeegerのUniform Material Law）。式(9)と式(10)）
9. 三菱エンジニアリングプラスチックス「ユーピロン・ノバレックス 技術資料 物性編」(2009) <https://www.m-ep.co.jp/assets/document/product/pdf/physicality.pdf>（ポリカーボネート。表3・8・1-1と表3・8・5-1）
10. T. Barriere, S. Carbillet, X. Gabrion, S. Holopainen, "Prediction of Short- to Long-Term Cyclic Deformation Behavior and Fatigue Life of Polymers", Polymers, 16(12), 1640 (2024) <https://doi.org/10.3390/polym16121640>（ポリカーボネート。引張、 $R = -1$ ）
11. NITE（製品評価技術基盤機構）「高分子破壊データベース 疲労試験」（NIMS Materials Data Repository） <https://mdr.nims.go.jp/datasets/d5a0a56c-5a1b-481b-8683-492dacb4092a>

---

[← 5. 疲労破壊](5_fatigue.md) ｜ [7. 寸法の決め方 →](7_dimensions.md)
