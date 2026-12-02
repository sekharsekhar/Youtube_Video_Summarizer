import streamlit as st

from transcript import extract_video_id, fetch_transcript, fetch_title
from chunking import chunk_by_time
from store import index_video, list_videos, delete_video
from qa import answer_question, summarize_video

st.set_page_config(page_title="YouTube Summariser + Q&A", page_icon="🎥", layout="wide")
st.title("🎥 YouTube Video Summariser + Q&A")

if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------- Sidebar: add and manage videos ----------
with st.sidebar:
    st.header("Add a video")
    url = st.text_input("YouTube URL")
    if st.button("Index video", type="primary") and url:
        try:
            with st.spinner("Fetching transcript and indexing..."):
                vid = extract_video_id(url)
                title = fetch_title(vid)
                segments = fetch_transcript(vid)
                chunks = chunk_by_time(segments, vid, video_title=title)
                n = index_video(chunks)
            st.success(f"Indexed '{title}' ({n} chunks)")
        except Exception as e:
            st.error(f"Could not index this video: {e}")

    st.divider()
    st.header("Indexed videos")
    videos = list_videos()
    if not videos:
        st.caption("Nothing indexed yet.")
    for vid, title in videos.items():
        c1, c2 = st.columns([5, 1])
        c1.write(title)
        if c2.button("🗑", key=f"del_{vid}"):
            delete_video(vid)
            st.rerun()

videos = list_videos()
if not videos:
    st.info("Add a YouTube video from the sidebar to get started.")
    st.stop()

# ---------- Tabs ----------
tab_qa, tab_summary = st.tabs(["💬 Ask questions", "📝 Summary"])

with tab_qa:
    selected = st.multiselect(
        "Search in (leave empty to search all videos)",
        options=list(videos.keys()),
        format_func=lambda v: videos[v],
    )

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander("Sources"):
                    for s in msg["sources"]:
                        st.markdown(f"- [{s['title']} @ {s['timestamp']}]({s['url']})")

    question = st.chat_input("Ask something about the video(s)...")
    if question:
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                answer, docs = answer_question(question, video_ids=selected or None)
            st.markdown(answer)
            sources = [
                {
                    "title": d.metadata.get("video_title") or d.metadata["video_id"],
                    "timestamp": d.metadata["timestamp"],
                    "url": d.metadata["url"],
                }
                for d in docs
            ]
            if sources:
                with st.expander("Sources"):
                    for s in sources:
                        st.markdown(f"- [{s['title']} @ {s['timestamp']}]({s['url']})")

        st.session_state.messages.append(
            {"role": "assistant", "content": answer, "sources": sources}
        )

with tab_summary:
    vid_choice = st.selectbox(
        "Choose a video", options=list(videos.keys()), format_func=lambda v: videos[v]
    )
    if st.button("Summarise"):
        with st.spinner("Summarising..."):
            st.markdown(summarize_video(vid_choice))