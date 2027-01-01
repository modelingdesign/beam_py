"""プログラムの解説（docs/program/）に写した行が、実際のプログラムと同じかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import pathlib                   # 解説とプログラムのファイルを開くために使う
import re                        # 解説から、プログラムを写した所を探すために使う

TOP_FOLDER = pathlib.Path(__file__).parent.parent    # リポジトリの一番上のフォルダ


def test_copied_lines():
    """「# tawami/solver.py」のように、ファイルの名前で始まる所の行が、そのファイルにもあるか（「# …」は、省いた所の印）"""
    different_lines = []
    for document in (TOP_FOLDER/"docs/program").glob("*.md"):
        text = document.read_text(encoding="utf-8")
        for program_name, copied_text in re.findall(r"```python\n# (tawami/\S+)\n(.*?)```", text, flags=re.DOTALL):
            program_lines = [line.strip() for line in (TOP_FOLDER/program_name).read_text(encoding="utf-8").split("\n")]
            for line in copied_text.split("\n"):
                if line.strip() not in [*program_lines, "", "# …"]:
                    different_lines.append(f"{document.name}：{line.strip()}")
    assert different_lines == []
