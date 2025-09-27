import os
import cv2
import openpyxl



#  ✅ Step 2: Extract plots from Excel
def extract_white_sheet_images(excel_file, output_folder="output/plots"):
    wb = openpyxl.load_workbook(excel_file)
    sheet = wb["white"]

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    white_map = {
        8: "pci",
        7: "rsrp",
        6: "rsrq",
        5: "sinr",
        4: "throughput",
        0: "earfcn"
    }

    white_images = {}
    for idx, image in enumerate(sheet._images):
        if idx in white_map:
            name = white_map[idx]
            img_path = os.path.join(output_folder, f"plot_{name}.png")
            img_bytes = image._data()
            with open(img_path, "wb") as f:
                f.write(img_bytes)
            white_images[name] = img_path
    return white_images

def extract_google_images(excel_file, output_folder="output/plots"):
    wb = openpyxl.load_workbook(excel_file)
    sheet = wb.worksheets[0]
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    google_images = {}
    for idx, image in enumerate(sheet._images):
        if idx == 9:
            name = "google_earth"
            img_path = os.path.join(output_folder, f"plot_{name}.png")
            with open(img_path, "wb") as f:
                f.write(image._data())
            google_images[name] = img_path
    return google_images
