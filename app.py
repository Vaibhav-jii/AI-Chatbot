import streamlit as st
import os
from utils.loader import load_pdf
from utils.vector_store import create_vector_db
from utils.rag_chain import get_qa_chain
from utils.summary import generate_summary
from utils.quiz import generate_quiz

st.set_page_config(
    page_title="Smart Tutor AI",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    /* Main background */
    .stApp {
        background-color: #1a1a2e;
        color: #ffffff;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #16213e;
        border-right: 1px solid #7c3aed;
    }
    
    /* Sidebar text */
    [data-testid="stSidebar"] * {
        color: #ffffff !important;
    }

    /* Cards */
    .card {
        background-color: #16213e;
        border-radius: 12px;
        padding: 24px;
        margin: 10px 0;
        border: 1px solid #2d2d5e;
    }

    /* Metric cards */
    .metric-card {
        background-color: #1f2b47;
        border-radius: 12px;
        padding: 20px;
        text-align: left;
        border: 1px solid #2d2d5e;
    }

    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        margin: 8px 0;
    }

    .metric-label {
        font-size: 14px;
        color: #9ca3af;
    }

    /* Buttons */
    .stButton > button {
        background-color: #7c3aed;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        width: 100%;
        transition: background-color 0.2s;
    }

    .stButton > button:hover {
        background-color: #6d28d9;
        color: white;
    }

    /* Input fields */
    .stTextInput > div > div > input {
        background-color: #1f2b47;
        color: #ffffff;
        border: 1px solid #2d2d5e;
        border-radius: 8px;
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        background-color: #1f2b47;
        border-radius: 12px;
        border: 2px dashed #7c3aed;
        padding: 20px;
    }

    /* Success messages */
    .stSuccess {
        background-color: #1a3a2a;
        border: 1px solid #22c55e;
        border-radius: 8px;
    }

    /* Headers */
    h1, h2, h3 {
        color: #ffffff;
    }

    /* Brand title */
    .brand-title {
        font-size: 28px;
        font-weight: 800;
        color: #7c3aed;
        margin-bottom: 4px;
    }

    .brand-subtitle {
        font-size: 13px;
        color: #9ca3af;
        margin-bottom: 24px;
    }

    /* Tip box */
    .tip-box {
        background-color: #1f2b47;
        border: 1px solid #7c3aed;
        border-radius: 10px;
        padding: 14px 20px;
        margin-bottom: 24px;
        font-size: 14px;
        color: #c4b5fd;
    }

    /* Response box */
    .response-box {
        background-color: #1f2b47;
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #7c3aed;
        margin-top: 16px;
        white-space: pre-wrap;
    }

    /* Hide streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Session state init
if "uploaded_docs" not in st.session_state:
    st.session_state.uploaded_docs = []
if "full_text" not in st.session_state:
    st.session_state.full_text = ""
if "db_ready" not in st.session_state:
    st.session_state.db_ready = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Sidebar
with st.sidebar:
    st.markdown('<div class="brand-title">📚 Smart Tutor</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-subtitle">Study smarter, not longer</div>', unsafe_allow_html=True)
    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        ["🏠 Dashboard", "📁 Library", "💬 Chat", "🧠 Quiz", "📄 Summary"],
        label_visibility="collapsed"
    )

# Dashboard Page
if page == "🏠 Dashboard":
    st.markdown("## Welcome back! 👋")
    st.markdown("*Here's your study overview*")

    st.markdown("""
    <div class="tip-box">
        💡 Tip: Go to the <b>Library</b> and upload your PDFs first. Then use Chat, Quiz, and Summary.
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">📁 Materials Uploaded</div>
            <div class="metric-value">{len(st.session_state.uploaded_docs)}</div>
            <div class="metric-label">PDFs in library</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">🧠 DB Status</div>
            <div class="metric-value">{"✅ Ready" if st.session_state.db_ready else "⏳ Empty"}</div>
            <div class="metric-label">Vector database</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">💬 Questions Asked</div>
            <div class="metric-value">{len(st.session_state.chat_history)}</div>
            <div class="metric-label">This session</div>
        </div>
        """, unsafe_allow_html=True)

# Library Page
elif page == "📁 Library":
    st.markdown("## 📁 Library")
    st.markdown("Upload your study materials here.")

    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])

    if uploaded_file:
        os.makedirs("uploads", exist_ok=True)
        file_path = os.path.join("uploads", uploaded_file.name)

        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        if uploaded_file.name not in st.session_state.uploaded_docs:
            st.session_state.uploaded_docs.append(uploaded_file.name)

        with st.spinner("Processing PDF and creating vector database..."):
            docs = load_pdf(file_path)
            create_vector_db(docs)
            st.session_state.full_text = " ".join([doc.page_content for doc in docs])
            st.session_state.db_ready = True

        st.success(f"✅ {uploaded_file.name} uploaded and processed!")

    if st.session_state.uploaded_docs:
        st.markdown("### 📂 Uploaded Files")
        for f in st.session_state.uploaded_docs:
            st.markdown(f"""
            <div class="card">
                📄 {f}
            </div>
            """, unsafe_allow_html=True)

# Chat Page
elif page == "💬 Chat":
    st.markdown("## 💬 Ask Your Notes")

    if not st.session_state.db_ready:
        st.warning("⚠️ Please upload a PDF in the Library first.")
    else:
        user_question = st.text_input("Ask anything from your notes", placeholder="e.g. What is machine learning?")

        if st.button("Ask AI"):
            if user_question:
                with st.spinner("Thinking..."):
                    qa_chain = get_qa_chain()
                    response = qa_chain.invoke(user_question)
                    st.session_state.chat_history.append({
                        "question": user_question,
                        "answer": response
                    })

        if st.session_state.chat_history:
            st.markdown("### 🗨️ Chat History")
            for chat in reversed(st.session_state.chat_history):
                st.markdown(f"""
                <div class="card">
                    <b style="color:#c4b5fd;">You:</b> {chat['question']}<br><br>
                    <b style="color:#22c55e;">AI:</b> {chat['answer']}
                </div>
                """, unsafe_allow_html=True)

# Quiz Page
elif page == "🧠 Quiz":
    st.markdown("## 🧠 Quiz Generator")

    if not st.session_state.db_ready:
        st.warning("⚠️ Please upload a PDF in the Library first.")
    else:
        if st.button("Generate Quiz"):
            with st.spinner("Generating quiz..."):
                quiz = generate_quiz(st.session_state.full_text[:4000])
                st.markdown(f"""
                <div class="response-box">{quiz}</div>
                """, unsafe_allow_html=True)

# Summary Page
elif page == "📄 Summary":
    st.markdown("## 📄 AI Summary")

    if not st.session_state.db_ready:
        st.warning("⚠️ Please upload a PDF in the Library first.")
    else:
        if st.button("Generate Summary"):
            with st.spinner("Generating summary..."):
                summary = generate_summary(st.session_state.full_text[:4000])
                st.markdown(f"""
                <div class="response-box">{summary}</div>
                """, unsafe_allow_html=True)