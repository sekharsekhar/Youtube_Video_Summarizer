import sys
from transcript import extract_video_id, fetch_transcript

url = sys.argv[1]
vid = extract_video_id(url)
segs = fetch_transcript(vid)
print(f"OK: {len(segs)} segments")
print(segs[0]["text"])