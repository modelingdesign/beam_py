"""配布のための設定（pyproject.toml）が、ほかのファイルと食い違っていないかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import pathlib                   # ファイルを開くために使う
import re                        # ライブラリの名前だけを取り出すために使う
import subprocess                # 別の Python を動かすために使う
import sys                       # 今動いている Python の場所を調べるために使う
import tomllib                   # pyproject.toml を読むために使う

TOP_FOLDER = pathlib.Path(__file__).parent.parent    # リポジトリの一番上のフォルダ


def library_names(text):
    """「plotly>=6」のような書き方が並んだ文字から、ライブラリの名前だけを取り出す"""
    return set(re.findall(r"^\W*([a-z]+)", text, flags=re.MULTILINE))    # ^\W*：行の始まりと、その後ろの記号


def test_libraries():
    """使うライブラリが、pyproject.toml、requirements.txt、tawami/__init__.py の印の、3か所で同じか"""
    settings = tomllib.loads((TOP_FOLDER/"pyproject.toml").read_text(encoding="utf-8"))
    package_libraries = library_names("\n".join(settings["project"]["dependencies"]))
    assert library_names((TOP_FOLDER/"requirements.txt").read_text(encoding="utf-8")) == package_libraries | {"pytest"}    # pytest は、テストだけに使う
    mark = re.search(r"# dependencies = \[(.*?)\]", (TOP_FOLDER/"tawami/__init__.py").read_text(encoding="utf-8"))[1]
    assert library_names(mark.replace(",", "\n")) == package_libraries - {"marimo"}    # marimo は、Web ページには初めから入っている


def test_calculation_without_marimo():
    """計算、判定、グラフが、marimo（操作画面のライブラリ）を読み込まずに動くか（marimo が変わって画面が動かなくなっても、計算は使えるようにするため）"""
    program = "import sys, tawami; print('marimo' in sys.modules)"    # 別の Python で、tawami だけを読み込んで、marimo も読み込まれたかを調べる
    result = subprocess.run([sys.executable, "-c", program], cwd=TOP_FOLDER, capture_output=True, text=True)
    assert result.stdout.strip() == "False", result.stderr
