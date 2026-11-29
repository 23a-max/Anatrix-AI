
import streamlit as st
import hashlib

from document_utils import (
    extract_text,
    split_text,
    create_embeddings,
    semantic_search
)

from chatbot import (
    get_ai_response_stream,
    get_available_models
)

from db import (
    init_db,
    create_chat,
    get_chats,
    get_messages,
    add_message,
    update_chat_title,
    delete_chat
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Anatrix-AI",
    page_icon="🤖",
    layout="wide"
)


# ==================================================
# DATABASE INITIALIZATION
# ==================================================

init_db()


# ==================================================
# SESSION STATE
# ==================================================

if "active_chat_id" not in st.session_state:
    st.session_state.active_chat_id = create_chat()

if "documents" not in st.session_state:
    st.session_state.documents = {}

if "document_upload_version" not in st.session_state:
    st.session_state.document_upload_version = {}


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown("""
<style>

.stApp {
    background-color: #0b0f19;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263244;
}

[data-testid="stSidebar"] h1 {
    color: #8bafff;
}

.main-title {
    font-size: 42px;
    font-weight: 750;
    text-align: center;
    margin-top: 25px;
    color: #e2e8f0;
}

.subtitle {
    text-align: center;
    color: #94a3b8;
    margin-bottom: 30px;
}

.stChatMessage {
    background: #151e2e;
    border: 1px solid #263244;
    border-radius: 15px;
}

[data-testid="stChatInput"] {
    border: 1px solid #39465c;
    border-radius: 15px;
}

.footer {
    text-align: center;
    color: #64748b;
    font-size: 12px;
    margin-top: 30px;
}

</style>
""", unsafe_allow_html=True)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.title("🤖 Anatrix-AI")
    st.caption("Your personal AI assistant")
    st.caption("Anatrix-AI v6.0")

    st.divider()

    # ----------------------------------------------
    # AI MODEL SELECTOR
    # ----------------------------------------------

    available_models = get_available_models()

    st.markdown("### 🧠 AI Model")

    if not available_models:
        st.error("No Groq models are available.")
        st.stop()

    default_model = (
        "openai/gpt-oss-20b"
        if "openai/gpt-oss-20b" in available_models
        else available_models[0]
    )

    if (
        "selected_model" not in st.session_state
        or st.session_state.selected_model not in available_models
    ):
        st.session_state.selected_model = default_model

    selected_model = st.selectbox(
        "Choose your AI model",
        options=available_models,
        key="selected_model"
    )

    st.caption(f"Active model: {selected_model}")

    st.divider()

    # ----------------------------------------------
    # DOCUMENT UPLOAD
    # ----------------------------------------------

    st.markdown("### 📄 Document Q&A")

    active_id = st.session_state.active_chat_id

    upload_version = st.session_state.document_upload_version.get(
        active_id, 0
    )

    uploaded_file = st.file_uploader(
        "Upload PDF or TXT",
        type=["pdf", "txt"],
        key=f"document_{active_id}_{upload_version}"
    )

    if uploaded_file is not None:

        file_bytes = uploaded_file.getvalue()

        content_hash = hashlib.sha256(
            file_bytes
        ).hexdigest()

        current_document = st.session_state.documents.get(active_id)

        # Process a new or changed document
        if (
            current_document is None
            or current_document.get("content_hash") != content_hash
        ):

            try:

                with st.spinner("Extracting document text..."):

                    document_text = extract_text(uploaded_file)

                if not document_text.strip():

                    st.warning(
                        "No readable text found. "
                        "This may be a scanned PDF."
                    )

                else:

                    chunks = split_text(document_text)

                    if not chunks:
                        st.warning("No text chunks were generated.")

                    else:

                        with st.spinner(
                            "Generating document embeddings..."
                        ):

                            embeddings = create_embeddings(chunks)

                        st.session_state.documents[active_id] = {
                            "filename": uploaded_file.name,
                            "content_hash": content_hash,
                            "chunks": chunks,
                            "embeddings": embeddings
                        }

                        st.success(
                            "Document processed successfully!"
                        )

            except Exception as error:

                st.error(f"Document processing error: {error}")

    # Display active document
    current_document = st.session_state.documents.get(active_id)

    if current_document:

        st.success(
            f"📎 {current_document['filename']}"
        )

        st.caption(
            f"{len(current_document['chunks'])} text chunks available"
        )

        if st.button(
            "🗑️ Remove Document",
            use_container_width=True,
            key=f"remove_document_{active_id}"
        ):

            st.session_state.documents.pop(active_id, None)

            st.session_state.document_upload_version[active_id] = (
                upload_version + 1
            )

            st.rerun()

    st.divider()

    # ----------------------------------------------
    # NEW CHAT
    # ----------------------------------------------

    if st.button(
        "＋ New Chat",
        use_container_width=True
    ):

        st.session_state.active_chat_id = create_chat()
        st.rerun()

    st.divider()

    # ----------------------------------------------
    # CONVERSATION MANAGEMENT
    # ----------------------------------------------

    st.markdown("### Recent Conversations")

    chats = get_chats()

    for chat in chats:

        chat_id = chat["id"]
        title = chat["title"]

        display_title = (
            title[:27] + "..."
            if len(title) > 27
            else title
        )

        active = (
            chat_id == st.session_state.active_chat_id
        )

        label = f"{'● ' if active else ''}{display_title}"

        if st.button(
            label,
            key=f"chat_{chat_id}",
            use_container_width=True
        ):

            st.session_state.active_chat_id = chat_id
            st.rerun()

        with st.expander(
            f"Manage: {display_title}",
            expanded=False
        ):

            # Rename conversation
            new_title = st.text_input(
                "Conversation name",
                value=title,
                key=f"rename_input_{chat_id}"
            )

            if st.button(
                "✏️ Rename",
                key=f"rename_button_{chat_id}",
                use_container_width=True
            ):

                new_title = new_title.strip()

                if new_title:

                    update_chat_title(
                        chat_id,
                        new_title[:100]
                    )

                    st.success("Conversation renamed!")
                    st.rerun()

                else:

                    st.warning("Enter a valid name.")

            st.divider()

            # Delete confirmation
            confirm_delete = st.checkbox(
                "I want to delete this conversation",
                key=f"confirm_delete_{chat_id}"
            )

            if st.button(
                "🗑️ Delete Conversation",
                key=f"delete_button_{chat_id}",
                disabled=not confirm_delete,
                use_container_width=True
            ):

                delete_chat(chat_id)

                # Remove its session document too
                st.session_state.documents.pop(chat_id, None)
                st.session_state.document_upload_version.pop(
                    chat_id, None
                )

                if chat_id == st.session_state.active_chat_id:

                    remaining_chats = get_chats()

                    if remaining_chats:

                        st.session_state.active_chat_id = (
                            remaining_chats[0]["id"]
                        )

                    else:

                        st.session_state.active_chat_id = create_chat()

                st.rerun()

    st.divider()

    st.caption("AI Engine: Groq")
    st.caption("Database: SQLite")
    st.caption("Retrieval: Semantic Search")
    st.caption("Streaming: Enabled")
    st.caption("Anatrix-AI v6.0")


# ==================================================
# ACTIVE CONVERSATION
# ==================================================

active_chat_id = st.session_state.active_chat_id

messages = get_messages(active_chat_id)


# ==================================================
# HEADER
# ==================================================

st.markdown(
    '<div class="main-title">Anatrix-AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Your intelligent personal AI assistant.'
    '</div>',
    unsafe_allow_html=True
)


# ==================================================
# WELCOME SCREEN
# ==================================================

if not messages:

    st.markdown("### 👋 Welcome! What can I help you with?")

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "💻 **Programming**\n\n"
            "Learn Python, Java and DSA."
        )

    with col2:

        st.info(
            "🧠 **AI & Technology**\n\n"
            "Explore AI and machine learning."
        )


# ==================================================
# DISPLAY CHAT HISTORY
# ==================================================

for message in messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==================================================
# CHAT INPUT AND PROCESSING
# ==================================================

if prompt := st.chat_input("Message Anatrix-AI..."):

    # ----------------------------------------------
    # SAVE USER MESSAGE
    # ----------------------------------------------

    add_message(
        active_chat_id,
        "user",
        prompt
    )

    # Set conversation title for new chats
    if not messages:

        title = prompt.strip().replace("\n", " ")

        if len(title) > 40:
            title = title[:40] + "..."

        update_chat_title(
            active_chat_id,
            title
        )

    # Display user message
    with st.chat_message("user"):

        st.markdown(prompt)

    # ----------------------------------------------
    # PREPARE CHAT HISTORY
    # ----------------------------------------------

    history = [
        {
            "role": message["role"],
            "content": message["content"]
        }
        for message in messages
    ]

    # ----------------------------------------------
    # SEMANTIC DOCUMENT RETRIEVAL
    # ----------------------------------------------

    ai_prompt = prompt

    current_document = st.session_state.documents.get(
        active_chat_id
    )

    if current_document:

        try:

            with st.spinner("Searching document..."):

                search_results = semantic_search(
                    prompt,
                    current_document["chunks"],
                    current_document["embeddings"],
                    top_k=3
                )

            if search_results:

                document_context = "\n\n".join(
                    result["text"]
                    for result in search_results
                )

                ai_prompt = f"""
You are Anatrix-AI, an intelligent document assistant.

Answer the user's question using the supplied document context.

DOCUMENT:
{current_document['filename']}

DOCUMENT CONTEXT:
{document_context}

USER QUESTION:
{prompt}

INSTRUCTIONS:
- Prioritize information from the document.
- Do not invent unsupported facts.
- If the answer is not available in the supplied context,
  clearly tell the user.
- Explain the answer clearly and accurately.
"""

            else:

                ai_prompt = f"""
The user has uploaded a document, but no relevant passages
were retrieved for this question.

Question: {prompt}

Tell the user that you could not find relevant information
in the retrieved document context. Do not invent an answer.
"""

        except Exception as error:

            st.error(f"Document retrieval error: {error}")

            ai_prompt = prompt

    # ----------------------------------------------
    # GROQ AI RESPONSE STREAMING
    # ----------------------------------------------

    with st.chat_message("assistant"):

        try:

            response = st.write_stream(
                get_ai_response_stream(
                    ai_prompt,
                    history=history,
                    model=selected_model
                ),
                cursor="▌"
            )

            # Save completed response
            if response:

                add_message(
                    active_chat_id,
                    "assistant",
                    response
                )

            else:

                st.warning(
                    "Anatrix-AI returned an empty response."
                )

        except Exception as error:

            st.error(
                f"Anatrix-AI encountered an error: {error}"
            )


# ==================================================
# FOOTER
# ==================================================

st.markdown(
    '<div class="footer">'
    'Anatrix-AI • Python • Streamlit • Groq • SQLite • Semantic RAG'
    '</div>',
    unsafe_allow_html=True
)
