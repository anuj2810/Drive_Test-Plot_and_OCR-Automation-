# Drive Test Plot and OCR Automation

Automates generation of site-specific ATP/drive test reports by:
- Extracting plot and legend images from Excel sheets.
- Running OCR on combined legend images using Azure Computer Vision.
- Updating Word templates with counts/percentages from OCR.
- Replacing plot placeholders in Word with extracted images.

## Project Structure
- `main.py` — entry point; loads `.env` and runs the full workflow.
- `src/`
  - `work_flow.py` — orchestrates the end-to-end process per site ID and band.
  - `extract_legends.py` — crops legend areas from Excel images and combines them.
  - `extract_plots.py` — extracts plot and Google Earth images from Excel sheets.
  - `update_word.py` — replaces placeholders in Word with OCR-derived values.
  - `replace_images.py` — swaps images inside Word documents.
- `ocr/`
  - `Azure_ocr1.py` — OCR helper that returns structured ranges, counts, percents.
  - `Azure_ocr.py` — simple OCR example script.
- `input/` — local inputs (Docx templates and Excel sources). Ignored by Git.
- `.env` — stores secrets like Azure credentials. Ignored by Git.

## Requirements
- Python 3.10+
- Packages:
  - `requests`
  - `openpyxl`
  - `opencv-python` (cv2)
  - `python-docx`
  - `numpy`
  - Optional: `python-dotenv` (not required; `main.py` loads `.env` manually)

## Configuration
Secrets are stored in `.env` at the repo root and loaded at startup by `main.py`.

Required variables:
```
AZURE_SUBSCRIPTION_KEY=your_key_here
AZURE_ENDPOINT=https://your-resource-name.cognitiveservices.azure.com
```

> Note: Both `ocr/Azure_ocr1.py` and `ocr/Azure_ocr.py` read these values from the environment and will error if they are missing.

## Inputs
Organize your inputs under `input/`:
- `input/Docx Input/<SITE_ID>/<BAND>.docx` — Word template per band (e.g., `700.docx`, `850.docx`).
- `input/Export Input/<SITE_ID>/<BAND>.xlsx` — Excel export with plots and legends.

In `src/work_flow.py` you can adjust the folder roots:
- `DOCX_ROOT = "input/Docx Input/trial"`
- `EXCEL_ROOT = "input/Export Input/trial"`
- `OUTPUT_ROOT = <your output directory>`

## Usage
Run the full automation from the repo root:
```
python main.py
```
You will be prompted for the number of site IDs and each site ID value. The workflow will:
- Extract and combine legends.
- Perform OCR to obtain counts / percentages.
- Update placeholders in the Word template.
- Extract plot images and replace them in the document.
- Save the final report in `OUTPUT_ROOT/<cleaned_site_id>/<band>.docx` and clean up temp folders.

## Placeholders in Word
`update_word.py` replaces placeholders formatted as:
- `{RSRP_RANGE_1_COUNT}`, `{RSRP_RANGE_1_PERCENT}`
- `{RSRQ_RANGE_1_COUNT}`, `{RSRQ_RANGE_1_PERCENT}`
- `{SINR_RANGE_1_COUNT}`, `{SINR_RANGE_1_PERCENT}`
- `{DL_RANGE_1_COUNT}`, `{DL_RANGE_1_PERCENT}` (for Throughput)

It iterates indexes `1..N` depending on how many ranges OCR detected.

## Git Hygiene
- `.gitignore` excludes `input/` and `.env` to prevent accidental commit of sensitive data or large inputs.
- Do not commit secrets. Rotate your Azure keys if they are exposed.

## Troubleshooting
- Missing Azure credentials: ensure `.env` is present and values are correct.
- OCR errors: verify your Azure key, endpoint, and that the combined legend image is readable.
- Excel image indices: the extraction relies on specific indices; if your Excel layout changes, update mappings in `extract_legends.py` and `extract_plots.py`.

## Roadmap
- Add validation and friendlier error messages in `work_flow.py` for credentials.
- Optional switch to `python-dotenv` for standardized env loading.
- Add unit tests for parsing and placeholder replacement.