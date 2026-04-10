# 📄 PageIndex — AI Document Search Engine

An AI-powered document search and chat application built with **PageIndex.ai**, **LangGraph**, and **Streamlit**.

Upload PDFs → index them in the cloud → ask questions in natural language.

---

## 🚀 Features

* 🔍 **Semantic Search** — Ask questions across documents
* 💬 **Multi-turn Chat** — Context-aware conversations
* 📄 **PDF Upload & Indexing** — Automatic cloud processing
* ⚡ **Fast Retrieval** — Powered by PageIndex API
* 🎯 **Scoped Search** — Query specific documents or all
* 🧠 **LangGraph Pipeline** — Structured, reliable execution
* 🎨 **Modern UI** — Clean Streamlit interface

---

## 🏗️ Tech Stack

| Component        | Role                              |
| ---------------- | --------------------------------- |
| **PageIndex.ai** | Document indexing & retrieval API |
| **LangGraph**    | Search pipeline orchestration     |
| **Streamlit**    | Frontend UI                       |
| **Python**       | Backend logic                     |

---

## 📂 Project Structure

```
ai-document-search/
├── app.py                     # Streamlit app (UI + logic)
├── utils/
│   └── search_graph.py        # LangGraph pipeline
├── requirements.txt
├── .env                       # API key (not committed)
```

---

## ⚙️ Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/your-username/your-repo.git
cd your-repo
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add API key

Create a `.env` file:

```bash
PAGEINDEX_API_KEY=your_api_key_here
```

Get your API key from:
👉 [https://dash.pageindex.ai/api-keys](https://dash.pageindex.ai/api-keys)

---

### 4. Run the app

```bash
streamlit run app.py
```

Open in browser:

```
http://localhost:8501
```

---

## 🔄 How It Works

### 1. Upload Documents

* Upload PDFs via UI
* Files are sent to PageIndex
* Indexed into a hierarchical structure

---

### 2. Search Pipeline (LangGraph)

```
START
  ↓
validate_query
  ↓
retrieve_answer (PageIndex API)
  ↓
format_result
  ↓
END
```

---

### 3. Query Execution

* User query → sent to PageIndex
* Optional document filtering (`doc_ids`)
* Chat history included for context
* Returns AI-generated answer

---

## 💬 Modes

### 🔍 Search (Single Query)

* Ask one-off questions
* Fast responses

### 💬 Chat (Multi-turn)

* Maintains conversation history
* Follow-up questions supported

---

## 📤 Upload Flow

1. Select PDF(s)
2. Click **Upload & Index**
3. Wait ~30–120 seconds
4. Documents become **"Completed"**

---

## 🗂️ Document Management

* View document status
* Filter by completed docs
* Delete documents
* Refresh list

---

## ⚠️ Notes

* Requires **PageIndex API key**
* Documents are processed in the **cloud**
* Processing time depends on PDF size

---
