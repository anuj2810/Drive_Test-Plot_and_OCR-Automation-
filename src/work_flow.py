import os, re
import shutil
import time
from docx import Document

# 🧠 Updated imports with new function names and logic
from src.extract_legends import extract_and_combine_legends
from src.extract_plots import extract_white_sheet_images, extract_google_images
from src.update_word import update_values_using_placeholders
from src.replace_images import replace_selected_images
from ocr.Azure_ocr1 import azure_extract_counts

# 📁 Input Folder Roots
DOCX_ROOT = "input/Docx Input/trial"
EXCEL_ROOT = "input/Export Input/trial"
OUTPUT_ROOT = r"E:\Part Time job\Report Gen Soft\Export_Automatiion _final\OUTPUTS\trial"



def clean_site_id(site_id):
    # Remove all non-alphanumeric characters
    return re.sub(r'[^A-Za-z0-9]', '', site_id)



def get_user_site_ids():
    t = int(input(" No of  Site ID  exports Required :  ").strip())

    site_ids = []
    for i in range(t):
        raw_sid = input(f" Site ID {i+1}: ").strip()
        cleaned_sid = clean_site_id(raw_sid)
        site_ids.append((raw_sid, cleaned_sid))  # ✅ store both
    return site_ids


# ✅ Fetch file paths for each site ID and band
def fetch_band_files(cleaned_sid):

    # cleaned_id = clean_site_id(site_id)  # e.g., RA/67/BSNL ➝ RA67BSNL

    docx_path = os.path.join(DOCX_ROOT, cleaned_sid)
    excel_path = os.path.join(EXCEL_ROOT, cleaned_sid)

    band_inputs = {}
    for band in ["700", "850"]:
        word_file = os.path.join(docx_path, f"{band}.docx")
        excel_file = os.path.join(excel_path, f"{band}.xlsx")
        if os.path.exists(word_file) and os.path.exists(excel_file):
            band_inputs[band] = {
                "word": word_file,
                "excel": excel_file
            }
        else:
            print(f" Missing file for {cleaned_sid} - {band}")
    # cleaned_id = site_id
    return band_inputs

# run this for all complete Automation ok 

def run_band_automation(
    site_id, cleaned_id, band, word_path, excel_path,
    do_extract_legends=True,
    do_ocr=True,
    do_word_update=True,
    do_image_extraction=True,
    do_replace_images=True,
    do_cleanup=True
):
    print(f"🟢 Running automation for {site_id} - {band}...")

    output_folder = os.path.join(OUTPUT_ROOT, cleaned_id, band)
    output_folder1 = os.path.join(OUTPUT_ROOT, cleaned_id)
    legend_dir = os.path.join(output_folder, "legends")
    plots_dir = os.path.join(output_folder, "plots")
    temp_doc = os.path.join(output_folder, "temp_report.docx")
    final_doc = os.path.join(output_folder1, f"{band}.docx")

    # Step 0: Prepare directories
    if os.path.exists(output_folder):
        shutil.rmtree(output_folder)
    os.makedirs(legend_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)

    all_plot_texts = {}
    combined_legend_path = os.path.join(legend_dir, "legend_combined.png")

    # Step 1: Extract & Combine Legends
    if do_extract_legends:
        extract_and_combine_legends(excel_path, combined_legend_path)

    # Step 2: OCR
    if do_ocr:
        ocr_results = azure_extract_counts(combined_legend_path)
        for key in ["rsrp", "rsrq", "sinr", "throughput"]:
            if key in ocr_results:
                text_block = "\n".join([f"{rng} → ({cnt}) ({pct}%)" for rng, cnt, pct in ocr_results[key]])
                all_plot_texts[key] = text_block
                print(f"📊 {key.upper()} Text Block:\n{text_block}\n")

    shutil.copy(word_path, temp_doc)

    # Step 3: Copy Word template
    if do_word_update:
        # shutil.copy(word_path, temp_doc)
        update_values_using_placeholders(temp_doc, temp_doc, all_plot_texts)

    # Step 4: Extract plot images
    all_images = {}
    if do_image_extraction:
        white_images = extract_white_sheet_images(excel_path, plots_dir)
        google_images = extract_google_images(excel_path, plots_dir)
        all_images = {**white_images, **google_images}

    # Step 5: Replace images in Word
    if do_replace_images:
        replace_selected_images(temp_doc, all_images, final_doc)

    # Step 6: Cleanup
    if do_cleanup:
        try:
            if os.path.exists(final_doc) and os.path.exists(output_folder):
                shutil.rmtree(output_folder)
                print(f"🧹 Deleted folder: {output_folder}")
        except Exception as e:
            print(f"⚠️ Cleanup error: {e}")

    print(f"✅ Report ready: {final_doc}\n")


# run this for some selected Automation ok 
# def run_band_automation(
#     site_id, cleaned_id, band, word_path, excel_path,
#     do_extract_legends=False,
#     do_ocr=False,
#     do_word_update=False,
#     do_image_extraction=True,
#     do_replace_images=True,
#     do_cleanup=True
# ):
#     print(f"🟢 Running automation for {site_id} - {band}...")

#     output_folder = os.path.join(OUTPUT_ROOT, cleaned_id, band)
#     output_folder1 = os.path.join(OUTPUT_ROOT, cleaned_id)
#     legend_dir = os.path.join(output_folder, "legends")
#     plots_dir = os.path.join(output_folder, "plots")
#     temp_doc = os.path.join(output_folder, "temp_report.docx")
#     final_doc = os.path.join(output_folder1, f"{cleaned_id}_ATP_REPORT_L{band}.docx")

#     # Step 0: Prepare directories
#     if os.path.exists(output_folder):
#         shutil.rmtree(output_folder)
#     os.makedirs(legend_dir, exist_ok=True)
#     os.makedirs(plots_dir, exist_ok=True)

#     all_plot_texts = {}
#     combined_legend_path = os.path.join(legend_dir, "legend_combined.png")

#     # Step 1: Extract & Combine Legends
#     if do_extract_legends:
#         extract_and_combine_legends(excel_path, combined_legend_path)

#     # Step 2: OCR
#     if do_ocr:
#         ocr_results = azure_extract_counts(combined_legend_path)
#         for key in ["rsrp", "rsrq", "sinr", "throughput"]:
#             if key in ocr_results:
#                 text_block = "\n".join([f"{rng} → ({cnt}) ({pct}%)" for rng, cnt, pct in ocr_results[key]])
#                 all_plot_texts[key] = text_block
#                 print(f"📊 {key.upper()} Text Block:\n{text_block}\n")

#     shutil.copy(word_path, temp_doc)

#     # Step 3: Copy Word template
#     if do_word_update:
#         # shutil.copy(word_path, temp_doc)
#         update_values_using_placeholders(temp_doc, temp_doc, all_plot_texts)

#     # Step 4: Extract plot images
#     all_images = {}
#     if do_image_extraction:
#         white_images = extract_white_sheet_images(excel_path, plots_dir)
#         google_images = extract_google_images(excel_path, plots_dir)
#         all_images = {**white_images, **google_images}

#     # Step 5: Replace images in Word
#     if do_replace_images:
#         replace_selected_images(temp_doc, all_images, final_doc)

#     # Step 6: Cleanup
#     if do_cleanup:
#         try:
#             if os.path.exists(final_doc) and os.path.exists(output_folder):
#                 shutil.rmtree(output_folder)
#                 print(f"🧹 Deleted folder: {output_folder}")
#         except Exception as e:
#             print(f"⚠️ Cleanup error: {e}")

#     print(f"✅ Report ready: {final_doc}\n")




def run_full_automation():
    site_id_pairs = get_user_site_ids()  # [(raw_id, cleaned_id), ...]

    for index, (raw_id, cleaned_id) in enumerate(site_id_pairs):
        print(f" Processing Site ID: {raw_id}")

        band_files = fetch_band_files(cleaned_id)  # Use cleaned for paths

        for band, paths in band_files.items():
            # Pass cleaned_id for folders, raw_id available for matching CSV if needed
            run_band_automation(raw_id, cleaned_id, band, paths["word"], paths["excel"])

        if index != len(site_id_pairs) - 1:
            print("⏳ Waiting 15 seconds before processing next site...\n")
            time.sleep(15)

    print("  ✅ All reports generated successfully!")

