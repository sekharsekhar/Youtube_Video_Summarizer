import os
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv(override=True)

PERSIST_DIR = "chroma_db"
COLLECTION = "youtube_videos"
EMBED_MODEL = "models/gemini-embedding-001"


def get_vectorstore():
    return Chroma(
        collection_name=COLLECTION,
        embedding_function=GoogleGenerativeAIEmbeddings(
            model=EMBED_MODEL,
            google_api_key=os.getenv("GOOGLE_API_KEY"),
        ),
        persist_directory=PERSIST_DIR,
    )


def index_video(docs, batch_size=50):
    """Embed chunks and store them. Stable IDs mean re-indexing the same
    video updates it instead of creating duplicates."""
    vs = get_vectorstore()
    ids = [f"{d.metadata['video_id']}_{i}" for i, d in enumerate(docs)]
    for start in range(0, len(docs), batch_size):
        vs.add_documents(
            docs[start:start + batch_size],
            ids=ids[start:start + batch_size],
        )
    return len(docs)


def _video_filter(video_ids):
    if not video_ids:
        return None
    if len(video_ids) == 1:
        return {"video_id": video_ids[0]}
    return {"video_id": {"$in": list(video_ids)}}


def search(query, k=5, video_ids=None):
    """Top-k similar chunks, across all videos or only the given ones."""
    vs = get_vectorstore()
    return vs.similarity_search(query, k=k, filter=_video_filter(video_ids))


def list_videos():
    """Returns {video_id: title} for everything indexed."""
    vs = get_vectorstore()
    data = vs.get(include=["metadatas"])
    videos = {}
    for m in data["metadatas"]:
        videos[m["video_id"]] = m.get("video_title") or m["video_id"]
    return videos


def get_video_chunks(video_id):
    """All chunks of one video, in time order, as (text, metadata)."""
    vs = get_vectorstore()
    data = vs.get(where={"video_id": video_id}, include=["documents", "metadatas"])
    pairs = list(zip(data["documents"], data["metadatas"]))
    pairs.sort(key=lambda p: p[1]["start"])
    return pairs


def delete_video(video_id):
    vs = get_vectorstore()
    vs.delete(where={"video_id": video_id})