import os
import shutil
import zipfile
import re

# 設定
ADDON_NAME = "Material_Converter_addon"
RELEASES_DIR = "releases"

# リリースに含めるファイル（不要なファイルは除外）
FILES_TO_INCLUDE = ["__init__.py", "Material_Converter.py", "README.md", "LICENSE"]


def get_version():
    try:
        with open("__init__.py", "r", encoding="utf-8") as f:
            content = f.read()
        # "version": (1, 1, 3) のような文字列から数値を抽出
        match = re.search(
            r'"version"\s*:\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)', content
        )
        if match:
            return f"v{match.group(1)}_{match.group(2)}_{match.group(3)}"
    except Exception as e:
        print(f"Error reading version: {e}")
    return "v0_0_0"


def build():
    version = get_version()
    zip_filename = f"{ADDON_NAME}-{version}.zip"

    # 保存先のフォルダを作成
    if not os.path.exists(RELEASES_DIR):
        os.makedirs(RELEASES_DIR)

    zip_filepath = os.path.join(RELEASES_DIR, zip_filename)
    print(f"Building release: {zip_filepath}...")

    # テンポラリのフォルダ（Zipのルートとなるフォルダ）を作成
    temp_dir = ADDON_NAME
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)

    try:
        # 必要なファイルだけをテンポラリフォルダにコピー
        for file in FILES_TO_INCLUDE:
            if os.path.exists(file):
                shutil.copy2(file, os.path.join(temp_dir, file))
                print(f"  Copied: {file}")
            else:
                print(f"  Warning: '{file}' not found!")

        # Zipファイルを作成
        with zipfile.ZipFile(zip_filepath, "w", zipfile.ZIP_DEFLATED) as zipf:
            # テンポラリフォルダ内のファイルをZipに追加
            for root, _, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    # Zip内のパスを計算（UV_Packing_Helper_addon/... という階層にする）
                    arcname = os.path.relpath(file_path, os.path.dirname(temp_dir))
                    zipf.write(file_path, arcname)

        print(f"Successfully created {zip_filepath}")

    finally:
        # 終わったらテンポラリフォルダを削除して綺麗にする
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
            print("Cleaned up temporary files.")


if __name__ == "__main__":
    build()
