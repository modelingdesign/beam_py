"""数値を読みやすい文字に直す関数が、正しく動くかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
from tawami import texts                                    # 調べるファイル


def test_round_safely():
    """「以上」は切り上げ、「以下」は切り捨てて、有効数字3桁になるか"""
    assert texts.round_safely(20.42, "以上") == 20.5
    assert texts.round_safely(0.3777, "以下") == 0.377
    assert texts.round_safely(12345, "以上") == 12400


def test_factor_text():
    """画面に出す安全率が、切り捨てになるか。もともと3桁の数字は、そのまま出るか"""
    assert texts.factor_text(1.996) == "1.99"
    assert texts.factor_text(2.07) == "2.07" and texts.factor_text(2) == "2"


def test_number_text():
    """大きい数や小さい数が、1.83e+06 のような書き方にならないか"""
    assert texts.number_text(1830000) == "1830000"
    assert texts.number_text(0.09177) == "0.09177"
    assert texts.number_text(2.0) == "2"


def test_value_text():
    """値に、読みやすい単位が付くか。回数は、万や億を使った形になるか"""
    assert texts.value_text("delta", 0.7) == "0.7 [mm]"
    assert texts.value_text("I", 0.1429) == "0.1429 [mm⁴]"
    assert texts.value_text("N", 1e6) == "100万回"


def test_change_text():
    """1割増やしたときの変わり方が、安全率が比例する「何乗」と合うか"""
    assert texts.change_text(2) == "+21 [%]"                # 2乗に比例するとき：1.1 の2乗は 1.21
    assert texts.change_text(-1) == "-9 [%]"                # 反比例するとき：1/1.1 は 0.909
    assert texts.change_text(1e-9) == "変わらない"
