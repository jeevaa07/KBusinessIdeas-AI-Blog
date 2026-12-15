import streamlit as st
from ai_writer import generate_article, chat_with_ai
from blogger_client import publish_post, test_connection
from storage import read_log, record_post

st.set_page_config(page_title="KBusinessIdeas AI Blog Manager", page_icon="✍️", layout="wide")
st.title("KBusinessIdeas – AI Blog Manager")
st.caption("Free local AI using Ollama • Blogger publishing • India time")

if "article" not in st.session_state:
    st.session_state.article = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

with st.sidebar:
    st.header("Connection")
    if st.button("Test Blogger connection", use_container_width=True):
        try:
            info = test_connection()
            st.success(f"Connected: {info['name']}")
            st.write(info["url"])
        except Exception as e:
            st.error(str(e))
    st.info("Keep Ollama running. Blogger OAuth is required before publishing.")

tab1, tab2, tab3 = st.tabs(["Create & Publish", "AI Chatbot", "Publishing History"])

with tab1:
    topic = st.text_input("Article topic", placeholder="Example: 10 small business ideas in India")
    if st.button("Generate article with free AI", type="primary"):
        if not topic.strip():
            st.warning("Enter a topic first.")
        else:
            with st.spinner("Local AI is writing. This can take a few minutes on 8 GB RAM..."):
                try:
                    st.session_state.article = generate_article(topic.strip())
                    st.session_state.topic = topic.strip()
                    st.success("Article generated. Review it before publishing.")
                except Exception as e:
                    st.error(str(e))
    article = st.session_state.article
    if article:
        st.divider()
        st.subheader("Review article")
        title = st.text_input("Post title", value=article["title"])
        meta = st.text_area("Meta description (for your reference)", value=article["meta_description"])
        labels = st.text_input("Labels (comma separated)", value=", ".join(article.get("labels", [])))
        html = st.text_area("Article HTML – you can edit this", value=article["html"], height=420)
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Save as Blogger draft", use_container_width=True):
                try:
                    result = publish_post({"title": title, "html": html,
                        "labels": [x.strip() for x in labels.split(",") if x.strip()]}, draft=True)
                    record_post(article, result, st.session_state.get("topic", ""))
                    st.success(result["status"])
                except Exception as e:
                    st.error(str(e))
        with c2:
            confirm = st.checkbox("I reviewed this article and want to publish it publicly.")
            if st.button("Publish now", type="primary", disabled=not confirm, use_container_width=True):
                try:
                    result = publish_post({"title": title, "html": html,
                        "labels": [x.strip() for x in labels.split(",") if x.strip()]}, draft=False)
                    record_post(article, result, st.session_state.get("topic", ""))
                    st.success(f"Published: {result.get('url')}")
                except Exception as e:
                    st.error(str(e))

with tab2:
    st.subheader("Ask your KBusinessIdeas AI assistant")
    for item in st.session_state.chat_history:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
    prompt = st.chat_input("Ask for blog topics, SEO help, or article ideas...")
    if prompt:
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Thinking locally..."):
                try:
                    answer = chat_with_ai(prompt, st.session_state.chat_history[:-1])
                except Exception as e:
                    answer = f"AI error: {e}"
                st.markdown(answer)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})

with tab3:
    st.subheader("Recent posts")
    rows = read_log()
    if rows:
        st.dataframe(rows, use_container_width=True, hide_index=True)
    else:
        st.info("No posts recorded yet.")
