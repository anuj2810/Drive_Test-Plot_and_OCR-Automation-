import os
import requests
import time
import re


subscription_key = os.getenv("AZURE_SUBSCRIPTION_KEY")
endpoint = os.getenv("AZURE_ENDPOINT")
if not subscription_key or not endpoint:
    raise RuntimeError("Missing Azure credentials: set AZURE_SUBSCRIPTION_KEY and AZURE_ENDPOINT in environment.")
AZURE_OCR_URL = endpoint + "/vision/v3.2/read/analyze"


def azure_extract_counts(img_path, key="default"):
    import requests
    import time
    import re

    headers = {
        'Ocp-Apim-Subscription-Key': subscription_key,
        'Content-Type': 'application/octet-stream'
    }

    with open(img_path, "rb") as image_data:
        response = requests.post(AZURE_OCR_URL, headers=headers, data=image_data)

    if response.status_code != 202:
        raise Exception(f"Azure OCR failed: {response.status_code} - {response.text}")

    operation_url = response.headers["Operation-Location"]
    while True:
        try:
            result = requests.get(operation_url, headers={'Ocp-Apim-Subscription-Key': subscription_key})
        except requests.exceptions.ConnectionError:
            print("❌ Azure OCR failed during result polling.")
            exit(1)

        result_json = result.json()
        if result_json["status"] == "succeeded":
            break
        elif result_json["status"] == "failed":
            print("❌ Azure OCR processing failed.")
            exit(1)
        time.sleep(1)

    # Prepare lines
    text = ""
    lines = result_json["analyzeResult"]["readResults"][0]["lines"]
    for line in lines:
        text += line["text"] + "\n"
    text_lines = text.splitlines()

    # Data buckets
    data = {
        "rsrp": [],
        "rsrq": [],
        "sinr": [],
        "throughput": []
    }

    section_keywords = {
        "RSRP": "rsrp",
        "RSRQ": "rsrq",
        "SINR": "sinr",
        "Throughput": "throughput"
    }

    current_section = None
    i = 0
    while i < len(text_lines):
        line = text_lines[i].strip()

        # --- Step 1: Detect section heading ---
        for keyword in section_keywords:
            if keyword.lower() in line.lower():
                current_section = section_keywords[keyword]
                i += 1
                break
        else:
            # --- Step 2: Match range line ---
            range_line = line.strip().replace(" ", "").replace("Min", "-120").replace("Max", "Max")
            
            # Check next line for count and percent
            if i + 1 < len(text_lines):
                next_line = text_lines[i + 1].strip().replace(" ", "")
                try:
                    count_match = re.search(r"\((\d+)\)", next_line)
                    percent_match = re.search(r"\((\d{1,3}\.?\d{0,2})%\)", next_line)
                    
                    if count_match and percent_match and current_section:
                        count = count_match.group(1)
                        percent = percent_match.group(1)
                        data[current_section].append((range_line, count, percent))
                        i += 2
                        continue
                except:
                    pass

            # --- Step 3: Inline format handling ---
            combined_line = line.replace(" ", "")
            inline_match = re.match(r"(\[.*?\])\(?(\d+)\)?\(?(\d{1,3}\.?\d{0,2})%\)?", combined_line)
            if inline_match and current_section:
                rng, count, percent = inline_match.groups()
                data[current_section].append((rng, count, percent))
                i += 1
                continue

            # Move to next line if nothing matches
            i += 1

    return data


def main():
    import os

    # 🔁 OCR input image (merged image of all 4 plots)
    img_path = "output_legends\legend_combined.png"  # Replace with your actual image path

    # ✅ Call Azure OCR processing function
    result = azure_extract_counts(img_path)

    # ✅ Print the results nicely
    for section, entries in result.items():
        print(f"\n📊 {section.upper()} Data:")
        for rng, count, percent in entries:
            print(f"  {rng} → ({count}) ({percent}%)")

if __name__ == "__main__":
    main()
