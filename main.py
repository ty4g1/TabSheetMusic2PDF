import os
import shutil
import sys

from utils.yt_download import download_video
from utils.video_process import extract_sheet_music
from utils.pdf_create import create_tab_pdf

VIDEO_FOLDER = ".videos"
SHEET_FOLDER = ".sheets"
ICON_PATH = "assets/icon.svg"
OUTPUT_PATH = "output"

if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("Usage: python main.py <YouTube-URL>")
        sys.exit(1)

    url = sys.argv[1]
    title = download_video(url, VIDEO_FOLDER)

    video_path = os.path.join(VIDEO_FOLDER, f"{title}.mp4")
    sheet_output_folder = os.path.join(SHEET_FOLDER, title)

    extract_sheet_music(video_path, sheet_output_folder)
    create_tab_pdf(sheet_output_folder, title, url, ICON_PATH, OUTPUT_PATH)
    
    shutil.rmtree(VIDEO_FOLDER)
    shutil.rmtree(SHEET_FOLDER)
