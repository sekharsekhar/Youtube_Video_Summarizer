import os
import requests
from dotenv import load_dotenv

load_dotenv(override=True)
key = os.getenv("GOOGLE_API_KEY")

print("Found:", key is not None)
if key:
    print("Length:", len(key))
    print("Starts with AIza:", key.startswith("AIza"))
    print("Has quotes/spaces:", key != key.strip().strip('"').strip("'"))

    r = requests.get(
        "https://generativelanguage.googleapis.com/v1beta/models",
        params={"key": key.strip()},
        timeout=15,
    )
    print("Google says:", r.status_code)
    if r.status_code != 200:
        print(r.text[:300])