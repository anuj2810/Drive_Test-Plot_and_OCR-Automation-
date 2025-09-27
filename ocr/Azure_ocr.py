import os
import requests
import time

# Read Azure details from environment
subscription_key = os.getenv("AZURE_SUBSCRIPTION_KEY")
endpoint = os.getenv("AZURE_ENDPOINT")
if not subscription_key or not endpoint:
    raise RuntimeError("Missing Azure credentials: set AZURE_SUBSCRIPTION_KEY and AZURE_ENDPOINT in environment.")
ocr_url = endpoint + "/vision/v3.2/read/analyze"


# Replace with your local image path
image_path = 'output_legends\legend_combined2.png'



# Read the image file as binary
with open(image_path, "rb") as image_data:
    headers = {
        'Ocp-Apim-Subscription-Key': subscription_key,
        'Content-Type': 'application/octet-stream'
    }
    response = requests.post(ocr_url, headers=headers, data=image_data)

# Get the Operation-Location from headers
if response.status_code != 202:
    print("Error:", response.json())
    exit()

operation_url = response.headers["Operation-Location"]

# Wait for the result
print("Processing...")
while True:
    result = requests.get(operation_url, headers={'Ocp-Apim-Subscription-Key': subscription_key})
    result_json = result.json()

    if result_json['status'] == 'succeeded':
        break
    elif result_json['status'] == 'failed':
        print("OCR failed.")
        break
    time.sleep(1)

# Print detected text
print("\n--- OCR Result ---\n")
for read_result in result_json['analyzeResult']['readResults']:
    for line in read_result['lines']:
        print(line['text'])
