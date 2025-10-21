import streamlit as st
from PyPDF2 import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.chat_models import ChatOpenAI
from langchain.chains.question_answering import load_qa_chain
import uuid

st.set_page_config(page_title="PDF Chat Bot", page_icon="📘")

# put your OpenAI key here
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY_HERE"

# set up memory for chats and docs
if "chats" not in st.session_state:
    st.session_state.chats = {}
if "current_chat" not in st.session_state:
    st.session_state.current_chat = None
if "recent_docs" not in st.session_state:
    st.session_state.recent_docs = []

# sidebar – list of chats
st.sidebar.title("💬 Your Chats")

for cid, chat in list(st.session_state.chats.items()):
    col1, col2 = st.sidebar.columns([4, 1])
    with col1:
        if st.button(chat["name"], key=cid):
            st.session_state.current_chat = cid
            st.rerun()
    with col2:
        if st.button("🗑️", key=f"del_{cid}"):
            del st.session_state.chats[cid]
            if st.session_state.current_chat == cid:
                st.session_state.current_chat = None
            st.rerun()

# make a new chat
st.sidebar.markdown("---")
new_name = st.sidebar.text_input("Start a new chat", placeholder="Enter a name")
if st.sidebar.button("Create Chat"):
    if new_name.strip():
        chat_id = str(uuid.uuid4())
        st.session_state.chats[chat_id] = {
            "name": new_name,
            "history": [],
            "vector_store": None,
            "doc_name": None
        }
        st.session_state.current_chat = chat_id
        st.rerun()
    else:
        st.sidebar.warning("Please enter a name first!")

# main area
if st.session_state.current_chat:
    chat = st.session_state.chats[st.session_state.current_chat]
    st.header(f"🗂️ Chat: {chat['name']}")

    # upload PDF
    file = st.file_uploader("Upload a PDF file", type="pdf")

    if file:
        reader = PdfReader(file)
        text = ""
        for page in reader.pages:
            text += page.extract_text()

        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
        parts = splitter.split_text(text)

        embeddings = OpenAIEmbeddings(api_key=OPENAI_API_KEY)
        store = FAISS.from_texts(parts, embeddings)

        chat["vector_store"] = store
        chat["doc_name"] = file.name

        st.session_state.recent_docs.insert(0, {"vector_store": store, "name": file.name})
        st.session_state.recent_docs = st.session_state.recent_docs[:3]

        st.success(f"Added {file.name}")
    elif chat["vector_store"]:
        st.info(f"Using this chat’s document: {chat['doc_name']}")
    elif st.session_state.recent_docs:
        names = ", ".join([d["name"] for d in st.session_state.recent_docs])
        st.warning(f"No upload here. Using last 3 files: {names}")
    else:
        st.error("Please upload a document first.")

    # show chat messages
    for m in chat["history"]:
        st.write(f"**You:** {m['question']}")
        st.write(f"**Bot:** {m['answer']}")
        st.markdown("---")

    # ask something
    q = st.text_input("Ask a question")
    if st.button("Ask"):
        if not q.strip():
            st.warning("Type a question first.")
        else:
            with st.spinner("Thinking..."):
                if chat["vector_store"]:
                    sources = [chat["vector_store"]]
                elif st.session_state.recent_docs:
                    sources = [d["vector_store"] for d in st.session_state.recent_docs]
                else:
                    st.error("No docs to search.")
                    st.stop()

                all_matches = []
                for s in sources:
                    all_matches.extend(s.similarity_search(q))

                llm = ChatOpenAI(openai_api_key=OPENAI_API_KEY, model_name="gpt-3.5-turbo")
                chain = load_qa_chain(llm, chain_type="stuff")

                answer = chain.run(input_documents=all_matches, question=q)
                chat["history"].append({"question": q, "answer": answer})
                st.rerun()
else:
    st.title("📘 Simple PDF Chat Bot")
    st.write("""
    Create a new chat from the sidebar.
    Upload a PDF and ask questions about it.
    If you don’t upload a file, it will use the last 3 you’ve added.
    """)
