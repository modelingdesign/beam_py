"""操作画面を、ブラウザで開く（pip で入れた後に、「tawami」か「python -m tawami」と打つと動く）"""
import pathlib       # 画面のファイルの場所を調べるために使う
import signal        # Ctrl + C を、だれが受け取るかを決めるために使う
import subprocess    # marimo を、別のプログラムとして動かすために使う
import sys           # 今使っている Python の場所を調べるために使う


def open_screen():
    """操作画面を開く。終わるときは、打った所で Ctrl + C を押す"""
    screen_path = pathlib.Path(__file__).parent/"screen/app.py"                   # このファイルと同じフォルダの中にある
    command = [sys.executable, "-m", "marimo", "run", str(screen_path)]           # 「python -m marimo run …/app.py」と打つのと同じ
    # 別のプログラムとして動かす（この中で動かすと、plotly が marimo より先に読み込まれて、グラフを描くのに外のサイトが要るようになる）
    marimo_program = subprocess.Popen(command)
    signal.signal(signal.SIGINT, signal.SIG_IGN)                                  # Ctrl + C は marimo が受け取るので、ここでは何もしない
    marimo_program.wait()                                                         # marimo が終わるまで待つ


if __name__ == "__main__":    # 「python -m tawami」と打ったとき
    open_screen()
