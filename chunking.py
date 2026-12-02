from langchain_core.documents import Document

def format_time(seconds: float) -> str:
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def chunk_by_time(segments, video_id, video_title="", window=60, overlap=10):
    """
    Group transcript segments into ~`window`-second chunks.
    `overlap` seconds are repeated between neighbouring chunks so that
    answers spanning a boundary aren't lost.
    """
    docs = []
    i = 0
    n = len(segments)

    while i < n:
        chunk_start = segments[i]["start"]
        chunk_end_limit = chunk_start + window
        texts = []
        j = i
        while j < n and segments[j]["start"] < chunk_end_limit:
            texts.append(segments[j]["text"].replace("\n", " "))
            j += 1

        last = segments[j - 1]
        chunk_end = last["start"] + last["duration"]

        docs.append(
            Document(
                page_content=" ".join(texts),
                metadata={
                    "video_id": video_id,
                    "video_title": video_title,
                    "start": chunk_start,
                    "end": chunk_end,
                    "timestamp": format_time(chunk_start),
                    "url": f"https://www.youtube.com/watch?v={video_id}&t={int(chunk_start)}s",
                },
            )
        )

        # next chunk starts `overlap` seconds before this one ended
        next_start_time = chunk_end_limit - overlap
        i_next = i
        while i_next < n and segments[i_next]["start"] < next_start_time:
            i_next += 1
        i = i_next if i_next > i else j

    return docs

if __name__ == "__main__":
    from transcript import extract_video_id, fetch_transcript

    vid = extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
    segs = fetch_transcript(vid)
    chunks = chunk_by_time(segs, vid)
    print(f"{len(segs)} segments -> {len(chunks)} chunks")
    for c in chunks:
        print(c.metadata["timestamp"], "|", c.page_content[:80], "...")