# 🎥 YouTube Video Summariser + Q&A

Ask questions about any YouTube video and get answers with **clickable timestamp citations** that jump to the exact moment in the video. Index several videos and search across all of them at once.

**🔗 Live demo:** https://youtubevideosummarizer-ree4qvwov8x6pprbtua7wh.streamlit.app/

![Demo](docs/demo.gif)

## Features

- **Q&A with timestamp citations:** every answer cites its source as `[Video Title @ 3:42]`, with a link that opens the video at that moment
- **Multi-video search:** index many videos and query across all of them, or restrict a question to selected videos
- **Video summaries:** an overview plus key points, each tagged with a timestamp
- **Persistent vector store:** indexed videos are kept in ChromaDB between sessions
- **Model fallback:** if one Gemini model is overloaded or rate limited, the app tries the next one

## How it works

```
YouTube URL
    │
    ▼
youtube-transcript-api  →  transcript segments (text, start, duration)
    │
    ▼
Time-based chunking     →  ~60 s windows, 10 s overlap, timestamps kept in metadata
    │
    ▼
Gemini embeddings       →  vectors stored in ChromaDB (with video_id, timestamp, url)
    │
    ▼
Question  →  similarity search (optionally filtered by video)  →  top-k chunks
    │
    ▼
Gemini LLM with a grounded prompt  →  answer + [Title @ timestamp] citations
```

### Design choices

- **Time-based chunks instead of fixed character counts.** Transcript segments are only a few seconds long, so they are grouped into ~60-second windows. This keeps each chunk meaningful and lets every chunk map back to a precise moment in the video.
- **10-second overlap** between neighbouring chunks, so an answer that straddles a boundary isn't lost.
- **Timestamps stored as metadata**, so the citations come from the retrieval step itself rather than being guessed by the LLM.
- **Stable chunk IDs** (`video_id_index`), so re-indexing a video updates it instead of creating duplicates.
- **Metadata filtering** (`video_id`) enables multi-video search and per-video search with the same store.
- **Grounded prompt:** the model is told to answer only from the retrieved excerpts and to say so when the answer isn't there.

## Tech stack

| Layer | Tool |
|---|---|
| Transcripts | `youtube-transcript-api` |
| Orchestration | LangChain |
| Embeddings | Google Gemini (`gemini-embedding-001`) |
| Vector database | ChromaDB |
| LLM | Google Gemini |
| UI | Streamlit |

## Project structure

```
yt-rag/
├── app.py            # Streamlit UI
├── transcript.py     # URL parsing, transcript + title fetching
├── chunking.py       # time-based chunking with timestamp metadata
├── store.py          # ChromaDB indexing, search, listing, deletion
├── qa.py             # RAG answer chain, summaries, model fallback
├── requirements.txt
└── .env              # your API key (not committed)
```

## Run it locally

**1. Clone and install**

```bash
git clone https://github.com/sekharsekhar/yt-rag.git
cd yt-rag
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**2. Add your API key**

Create a free key at [Google AI Studio](https://aistudio.google.com) and put it in a `.env` file:

```
GOOGLE_API_KEY=your_key_here
```

**3. Start the app**

```bash
streamlit run app.py
```

Open http://localhost:8501, paste a YouTube URL (the video must have captions), and click **Index video**.

## Usage

1. Add one or more videos from the sidebar.
2. Ask a question in the **Ask questions** tab. Leave the video selector empty to search everything, or pick specific videos.
3. Open **Sources** under an answer and click a timestamp to jump to that moment.
4. Use the **Summary** tab for an overview and key points of a single video.

## Known limitations

- **Captions required.** Videos without a transcript can't be indexed.
- **Cloud IP blocking.** YouTube often blocks transcript requests from cloud servers, so indexing new videos may fail on the hosted demo even though it works locally. The demo is best used with the pre-indexed videos, or run the app locally.
- **Hosted data is not persistent.** On Streamlit Community Cloud the disk resets when the app restarts, so videos indexed live there will disappear.
- **Free-tier API limits.** Gemini's free tier has per-minute request limits. If you hit one, wait a minute and retry.
- **Embedding model changes.** Vectors from different embedding models can't be mixed. If you change the model, delete `chroma_db/` and re-index.

## Possible improvements

- Retrieval evaluation: a small set of questions with expected timestamps, measuring hit rate and MRR
- Hybrid search (keyword + vector) and reranking
- Support for non-English transcripts and automatic translation
- Streaming answers and a chat history that persists across sessions

## Author

**Telukula Sekhar**: [GitHub](https://github.com/sekharsekhar) · [LinkedIn](https://linkedin.com/in/telukala-sekhar)
