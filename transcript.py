import re
from youtube_transcript_api import YouTubeTranscriptApi

def extract_video_id(url: str) -> str:
    patterns = [
        r"(?:v=)([A-Za-z0-9_-]{11})",
        r"youtu\.be/([A-Za-z0-9_-]{11})",
        r"embed/([A-Za-z0-9_-]{11})",
    ]
    for p in patterns:
        m = re.search(p, url)
        if m:
            return m.group(1)
    raise ValueError("Could not extract video ID from URL")

def fetch_transcript(video_id: str, languages=("en",)):
    api = YouTubeTranscriptApi()
    fetched = api.fetch(video_id, languages=list(languages))
    return [
        {"text": s.text, "start": s.start, "duration": s.duration}
        for s in fetched
    ]





def fetch_title(video_id: str) -> str:
    """Get the video title via YouTube's public oEmbed endpoint (no API key)."""
    try:
        r = requests.get(
            "https://www.youtube.com/oembed",
            params={"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"},
            timeout=10,
        )
        r.raise_for_status()
        return r.json().get("title", video_id)
    except Exception:
        return video_id







if __name__ == "__main__":
    vid = extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    segments = fetch_transcript(vid)
    print(f"{len(segments)} segments")
    print(segments[:3])