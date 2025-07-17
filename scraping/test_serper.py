# test_serper.py
import os
import requests
from dotenv import load_dotenv
load_dotenv()

SERPER_API_KEY = os.getenv("SERPER_API_KEY")

def serper_test():
    headers = {
        'X-API-KEY': SERPER_API_KEY,
        'Content-Type': 'application/json'
    }
    payload = {
        "q": "Tunisia inflation 2023",
        "gl": "us",
        "hl": "en",
        "num": 5
    }

    res = requests.post("https://google.serper.dev/search", headers=headers, json=payload)
    print(res.status_code)
    print(res.json())

serper_test()
