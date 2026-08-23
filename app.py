import io
from pathlib import Path
import zipfile
from PIL import Image
from rembg import remove
import streamlit as st

st.set_page_config(
    page_title="AI背景削除 一括アプリ", page_icon="📦", layout="centered"
)

st.title("📦 AI背景削除・一括処理Webアプリ")
st.write(
    "複数の商品画像をまとめてドラッグ＆ドロップ！一瞬で背景を削除して、ZIPファイルでまとめてダウンロードできます。"
)

# 複数ファイルのアップロード
uploaded_files = st.file_uploader(
    "画像を複数選択してドロップしてください (jpg, png)",
    type=["jpg", "jpeg", "png"],
    accept_multiple_files=True,
)

if uploaded_files:
  st.info(f"📁 選択された画像: **{len(uploaded_files)} 枚**")

  if st.button("🚀 一括で背景を削除する", type="primary"):
    # メモリ上にZIPファイルを作成するための準備
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
      progress_bar = st.progress(0)
      status_text = st.empty()

      for i, uploaded_file in enumerate(uploaded_files):
        status_text.text(
            f"🔄 処理中 ({i+1}/{len(uploaded_files)}): {uploaded_file.name}"
        )

        try:
          # 画像を開いて背景削除
          input_img = Image.open(uploaded_file)
          output_img = remove(input_img)

          # 処理後の画像をバイトデータに変換
          img_byte_arr = io.BytesIO()
          output_img.save(img_byte_arr, format="PNG")
          img_byte_arr = img_byte_arr.getvalue()

          # ZIP内のファイル名を設定（例: 元のファイル名_nobg.png）
          original_name = Path(uploaded_file.name).stem
          new_file_name = f"{original_name}_nobg.png"

          # ZIPに追加
          zip_file.writestr(new_file_name, img_byte_arr)

        except Exception as e:
          st.error(
              f"⚠️ エラー ({uploaded_file.name}): {e}"
          )

        # プログレスバーを進める
        progress_bar.progress((i + 1) / len(uploaded_files))

      status_text.text("✨ すべての処理が完了しました！")

    # バッファのポインタを先頭に戻す
    zip_buffer.seek(0)

    # まとめてダウンロードするボタンを表示
    st.success("🎉 背景削除とZIP圧縮が完了しました！")
    st.download_button(
        label="📥 背景削除済み画像をすべてZIPでダウンロード",
        data=zip_buffer,
        file_name="processed_images_nobg.zip",
        mime="application/zip",
    )