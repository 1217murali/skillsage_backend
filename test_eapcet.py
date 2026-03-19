import requests
import json

url = "http://127.0.0.1:8000/predict_eapcet/"
payload = {
    "rank": 40000,
    "category": "OC",
    "branch": "CSE",
    "gender": "M",
    "college_name": "GAYATHRI"
}

try:
    response = requests.post(url, json=payload)
    print("Status Code:", response.status_code)
    try:
        data = response.json()
        print(json.dumps(data, indent=2))
    except Exception as e:
        print("Failed to parse JSON:", e)
        print("Raw text:", response.text)
except Exception as e:
    print("Request failed:", e)
