"""操作画面を、ブラウザで開く（pip で入れた後に、「tawami」か「python -m tawami」と打つと動く）"""
import pathlib    # 画面のファイルの場所を調べるために使う
import runpy      # marimo を、「python -m marimo」と打ったときと同じように動かすために使う
import sys        # marimo に、開くファイルを伝えるために使う


def open_screen():
    """操作画面を開く。終わるときは、打った所で Ctrl + C を押す"""
    screen_path = pathlib.Path(__file__).parent/"screen/app.py"    # このファイルと同じフォルダの中にある
    sys.argv = ["marimo", "run", str(screen_path)]                 # 「python -m marimo run …/app.py」と打ったのと、同じ状態にする
    runpy.run_module("marimo", run_name="__main__")                # marimo を動かす（sympy などは、もう読み込んであるので、画面を2つ同時に開いても、読み込みがぶつからない）


if __name__ == "__main__":    # 「python -m tawami」と打ったとき
    open_screen()
