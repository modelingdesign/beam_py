"""応力の関数（曲げ応力と、一発破壊）"""
import sympy                                    # 数式を扱うライブラリ。使うときは、sympy.Eq のように「sympy.」を付ける
from tawami.variables import Z, M, sigma        # 断面係数、曲げモーメントの最大値、曲げ応力の最大値
from tawami.variables import strength           # 引張強さ


# 関数の引数と、返す4つの値（模式図、式、変数、関数自身）の説明は、sections.py の最初に書いてある
# 応力と、一発破壊に対する安全率を求める。どの断面と梁にも同じ式が使える

def bending_stress(sigma_B, S):
    figure = """
    曲げ応力（断面の上と下の端で最大）
    <-----|
       <--|
          |-->
          |----->  sigma
    sigma = M / Z
    S = sigma_B / sigma （一発破壊に対する安全率 ＝ 引張強さ / 応力。必要な値以上なら OK）
    """
    equations = [sympy.Eq(sigma, M/Z),                         # 曲げモーメントを応力に直す
                 sympy.Eq(strength, sigma_B),                  # 引張強さを、疲労の関数でも使えるようにする
                 sympy.Eq(S, strength/sigma)]                  # 安全率 ＝ 引張強さ ÷ 応力
    variables = {"sigma": sigma, "sigma_B": sigma_B, "S": S}
    return figure, equations, variables, bending_stress
