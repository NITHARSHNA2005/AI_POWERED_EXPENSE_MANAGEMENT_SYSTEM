import os
import requests
import json

url = "http://localhost:8000/process-invoices"
folder = "/Users/nitharshna/Desktop/elamiai/expense_ai/sample_invoices"

files = []
for file in os.listdir(folder):
    if file.endswith(".pdf"):
        files.append(("files", (file, open(os.path.join(folder, file), "rb"), "application/pdf")))

print(f"Sending {len(files)} files for processing (this may take a minute due to Grok processing)...")
response = requests.post(url, files=files)

try:
    data = response.json()
    with open("all_results.json", "w") as f:
        json.dump(data, f, indent=2)
    print(f"Success! Processed {data.get('processed_count', 0)} files. Check 'all_results.json' for full details.")
except Exception as e:
    print("Failed to parse JSON response:")
    print(response.text)

