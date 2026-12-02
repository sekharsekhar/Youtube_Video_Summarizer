import os
from dotenv import load_dotenv

load_dotenv()
key = os.getenv("GOOGLE_API_KEY")
print("Found:", key is not None)
if key:
    print("Length:", len(key))
    print("Starts with:", key[:4])
    print("Has spaces or quotes:", key != key.strip().strip('"').strip("'"))