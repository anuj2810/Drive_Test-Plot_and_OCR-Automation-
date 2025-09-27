import os
import cv2
import openpyxl
import numpy as np

# --- Custom crop boxes for each plot type: (left, top, right, bottom) ---
CROP_COORDINATES = {
    'rsrp':       (695, 8, 892, 134),
    'rsrq':       (705, 7, 891, 97),
    'sinr':       (715, 7, 892, 132),
    'throughput': (690, 8, 890, 115),
}

# --- Crop the legend area from an image based on plot type ---
def crop_legend_from_image(image, plot_type):
    if plot_type not in CROP_COORDINATES:
        raise ValueError(f"No crop coordinates defined for {plot_type}")
    
    left, top, right, bottom = CROP_COORDINATES[plot_type]
    crop = image[top:bottom, left:right]

    if crop.size == 0:
        raise ValueError(f"Empty crop for plot type: {plot_type}")
    
    return crop

# --- Extract, crop and combine all legends directly ---
def extract_and_combine_legends(excel_file, output_combined_path):
    wb = openpyxl.load_workbook(excel_file)
    sheet = wb.worksheets[0]

    legend_map = {
        7: "rsrp",
        6: "rsrq",
        5: "sinr",
        4: "throughput"
    }

    legend_crops = []

    for idx, image in enumerate(sheet._images):
        if idx in legend_map:
            plot_type = legend_map[idx]
            img_bytes = image._data()

            # Convert byte data to numpy array
            np_arr = np.frombuffer(img_bytes, np.uint8)
            full_img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            if full_img is None:
                raise ValueError(f"Failed to decode image for {plot_type}")

            cropped = crop_legend_from_image(full_img, plot_type)
            legend_crops.append(cropped)

    if not legend_crops:
        raise ValueError("No legend images were found or cropped.")

    # Resize to same width
    min_width = min(img.shape[1] for img in legend_crops)
    resized_imgs = [cv2.resize(img, (min_width, int(img.shape[0] * min_width / img.shape[1])))
                    for img in legend_crops]

    # Stack vertically
    combined = cv2.vconcat(resized_imgs)
    cv2.imwrite(output_combined_path, combined)
    print(f"📎 All legends joined and saved at: {output_combined_path}")


# --- Example usage ---
if __name__ == "__main__":
    excel_file_path = "./input/700.xlsx"  # Change this to your Excel file
    output_folder = "output_legends"
    extract_legends_from_excel(excel_file_path, output_folder)
