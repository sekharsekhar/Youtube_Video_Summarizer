import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from store import search, get_video_chunks

load_dotenv(override=True)

# If you get "model not found", change this to "gemini-2.5-flash"
LLM_MODELS = ["gemini-3.5-flash-lite", "gemini-3.6-flash"]


def get_llm(model):
    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        timeout=60,
        max_retries=1,
    )


def invoke_with_fallback(prompt):
    """Try each model in turn if one is overloaded or rate limited."""
    last_error = None
    for model in LLM_MODELS:
        try:
            return get_llm(model).invoke(prompt).content
        except Exception as e:
            msg = str(e)
            if any(code in msg for code in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED")):
                last_error = e
                continue
            raise
    raise last_error

QA_PROMPT = """You answer questions about YouTube videos using ONLY the transcript excerpts below.

Rules:
- If the answer is not in the excerpts, say you couldn't find it in the indexed videos.
- After each fact, cite its source in the form [Video Title @ timestamp], e.g. [My Talk @ 3:42].
- Be concise and clear. Do not invent anything that is not in the excerpts.

Excerpts:
{context}

Question: {question}

Answer:"""


def _format_context(docs):
    parts = []
    for d in docs:
        m = d.metadata
        title = m.get("video_title") or m["video_id"]
        parts.append(f"[{title} @ {m['timestamp']}]\n{d.page_content}")
    return "\n\n".join(parts)


def answer_question(question, video_ids=None, k=5):
    """Returns (answer_text, source_docs)."""
    docs = search(question, k=k, video_ids=video_ids)
    if not docs:
        return "No indexed videos to search yet. Add a video first.", []
    prompt = QA_PROMPT.format(context=_format_context(docs), question=question)
    return invoke_with_fallback(prompt), docs


SUMMARY_PROMPT = """Summarise this YouTube video transcript.

Give:
1. A 2-3 sentence overview.
2. 5-8 key points as bullets. Start each bullet with its timestamp like [3:42].

Video: {title}

Transcript (with timestamps):
{transcript}
"""


def summarize_video(video_id):
    chunks = get_video_chunks(video_id)
    if not chunks:
        return "Video not found in the index."
    title = chunks[0][1].get("video_title") or video_id
    transcript = "\n".join(f"[{m['timestamp']}] {text}" for text, m in chunks)
    return invoke_with_fallback(SUMMARY_PROMPT.format(title=title, transcript=transcript))