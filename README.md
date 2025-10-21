# 📘 PDF Chatbot using Streamlit and LangChain

A simple chatbot built with **Streamlit**, **LangChain**, and **OpenAI** that allows users to upload PDF documents, extract text, and prepare the data for question-answering using **FAISS** vector storage.

---

## 🚀 Features
- 📂 Upload and read PDF files
- ✂️ Automatically split text into smaller chunks
- 🧠 Generate embeddings using OpenAI
- ⚡ Store document vectors using FAISS
- 💬 (Coming soon) Ask questions based on your uploaded PDFs

---

## 🧩 Tech Stack
- **Python 3.10+**
- **Streamlit** – for the user interface  
- **LangChain** – for text processing and embeddings  
- **FAISS** – for vector storage and similarity search  
- **OpenAI API** – for generating embeddings  

---

## 📦 Installation

1. **Clone this repository**
   ```bash
   git clone https://github.com/<your-username>/pdf-chatbot-streamlit.git
   cd pdf-chatbot-streamlit

2. **Create and Activate the virtual environment**
   ```bash
    python -m venv venv
    venv\Scripts\activate    # for Windows
    source venv/bin/activate # for macOS/Linux

3. **Install Dependencies using requirements.txt**

4. **Dont forget to put your API Key**

4. **Run the app using "streamlit run chat_bot.py"**