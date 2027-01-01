"""材料の値（tawami/materials.py）が、解説の表と合っているかを確かめるテスト

使い方：リポジトリの一番上のフォルダで「python -m pytest」を実行する。
"""
import pathlib                               # 解説のファイルを開くために使う
from tawami.materials import MATERIALS       # 調べる値

DOCS_FOLDER = pathlib.Path(__file__).parent.parent/"docs/theory"    # 解説のうち、計算の考え方のフォルダ（このファイルの、2つ上のフォルダの中にある）


def read_table(file_name, section_number):
    """解説の1つの節にある表を読み取り、行ごとに、欄の文字のリストにして返す（例：[["ABS樹脂", "2300", "45", …], …]）"""
    text = (DOCS_FOLDER/file_name).read_text(encoding="utf-8")
    section = text.split(f"\n## {section_number} ")[1].split("\n## ")[0]    # この節の見出しから、次の見出しまでを取り出す
    rows = []
    for line in section.split("\n"):
        if line.startswith("|"):                                            # 表の行は「|」で始まる
            cells = line.strip("|").split("|")
            rows.append([cell.strip(" （）") for cell in cells])            # 欄の前後の空白と、代用した値に付けたかっこを取る
        elif rows:                                                          # 表が終わったら、読むのをやめる
            break
    return rows[2:]                                                         # 見出しの行と、「:--」の行は除く


def find_row(rows, material_name):
    """表から、材料の行を探す（解説では「ポリプロピレン」、プログラムでは「ポリプロピレン（PP）」と書く所もあるので、始まりの言葉が合う行を探す）"""
    matching_rows = [row for row in rows if material_name.startswith(row[0])]
    assert len(matching_rows) == 1, f"{material_name} の行が、解説の表に {len(matching_rows)} 個あります（1個のはず）"
    return matching_rows[0]


def test_fatigue_coefficients():
    """S-N曲線の係数が、解説の6.1節の表と同じか"""
    rows = read_table("6_materials.md", "6.1")
    assert len(rows) == len(MATERIALS)                                      # 解説だけにある材料や、プログラムだけにある材料が無いか
    for material_name, values in MATERIALS.items():
        row = find_row(rows, material_name)
        assert [float(row[2]), float(row[3])] == values["one_way"], material_name
        assert [float(row[4]), float(row[5])] == values["two_way"], material_name


def test_elastic_modulus_and_strength():
    """弾性率と引張強さが、解説の6.4節の表と同じか"""
    rows = read_table("6_materials.md", "6.4")
    assert len(rows) == len(MATERIALS)
    for material_name, values in MATERIALS.items():
        row = find_row(rows, material_name)
        assert float(row[1]) == values["E"], material_name
        assert float(row[2]) == values["sigma_B"], material_name


def test_target_S():
    """一発破壊に対する安全率の目標が、解説の4.5節の表と同じか。元に戻らなくなることを防げる大きさか"""
    rows = read_table("4_strength.md", "4.5")
    assert len(rows) == len(MATERIALS)
    for material_name, values in MATERIALS.items():
        material, strength, elastic_limit, how_to_decide, needed_S, target_S, source = find_row(rows, material_name)
        assert float(target_S) == values["target_S"], material_name
        if elastic_limit.endswith("以上"):                                  # 限界が「35以上」のように、はっきり決まっていない材料は、下の計算をしない
            continue
        assert abs(float(strength)/float(elastic_limit) - float(needed_S)) < 0.06, material_name    # 表の割り算が合っているか（丸めた分の差は許す）
        assert float(target_S) >= float(needed_S), material_name
