# 🤖 AI Task Manager (Agentic AI System)

An intelligent task management system powered by **multi-agent AI**, designed to plan, execute, and adapt tasks using memory, caching, and resilient LLM orchestration.

---

## 🚀 Problem Statement

Traditional task managers are static — they don’t understand context, adapt to changes, or reuse past knowledge.

This project solves that by building an **agentic AI system** that:
- Breaks down complex tasks into actionable steps  
- Learns from past interactions (memory)  
- Avoids redundant computation (caching)  
- Handles API failures gracefully (retry + fallback)  

---

## 🧠 Key Features

### 🔹 Multi-Agent System
- Built using **CrewAI**
- Includes:
  - **Planner Agent** → breaks tasks into steps  
  - **Executor Agent** → executes and saves results  

---

### 🔹 RAG (Retrieval-Augmented Generation)
- Uses **ChromaDB (Vector Database)**
- Stores summarized past tasks
- Retrieves relevant context for similar queries  
- Enables context-aware and adaptive responses  

---

### 🔹 Redis Caching ⚡
- Persistent key-value cache
- Avoids repeated LLM calls for identical queries  
- Dramatically improves response speed  
- Reduces API usage and cost  

---

### 🔹 Retry + Fallback System 🔁
- Handles API failures (e.g., rate limits, 503 errors)  
- Retries failed requests automatically  
- Falls back to alternative models when needed  

---

### 🔹 Streamlit UI 💬
- Interactive chat interface  
- Displays task history  
- Real-time execution feedback  

---

## 🏗️ Architecture
User Input
↓
Redis Cache (⚡ Fast Lookup)
↓ (miss)
Vector DB - Chroma (🧠 Context Retrieval)
↓
LLM (Gemini / fallback)
↓
CrewAI Agents (Planner + Executor)
↓
Result
↓
Store → Redis + Vector DB


---

## 🛠️ Tech Stack

| Component | Technology |
|----------|----------|
| LLM | Google Gemini API |
| Agent Framework | CrewAI |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Cache | Redis |
| Backend | Python |
| UI | Streamlit |

---

## ⚙️ How It Works

1. User enters a task  
2. System checks Redis cache  
   - If found → returns instantly ⚡  
3. Else:
   - Retrieves similar past tasks (RAG)  
   - Sends context + query to LLM  
   - Agents plan & execute task  
4. Result is:
   - Stored in Redis (cache)  
   - Stored in ChromaDB (memory)  

---

## 📦 Installation

```bash
pip install -r requirements.txt
```

## ▶️ Run the App
```bash
streamlit run app.py
```

## 📈 Future Improvements
1. Multi-LLM routing (Gemini + DeepSeek)
2. Semantic caching (similar queries → cache hit)
3. React-based frontend
4. Persistent vector DB in cloud

## 🎯 Highlights
1. Built a production-style AI system
2. Combines agents + memory + caching + UI
3. Optimized for performance, cost, and reliability