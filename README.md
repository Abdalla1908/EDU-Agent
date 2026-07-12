# EduAgent

> An intelligent, multi-agent educational assistant that answers questions, builds personalized study plans, and generates adaptive quizzes — grounded in your own uploaded course materials.

---

## Overview

EduAgent is a **Retrieval-Augmented Generation (RAG)** powered study companion built with a modular multi-agent architecture. It maintains a persistent memory of what you've studied, tracks your weak areas, and uses that context to deliver targeted, personalized learning experiences through a clean Streamlit interface.

```
Student Message → Intent Classification → Specialized Agent → RAG + Memory → Response
```

---

## Architecture

```
EduAgent/
├── App.py                   # Runner (better use: `streamlit run App.py`)
├── Main.py                  # Streamlit app entry point & UI controller
├── Agents/
│   ├── orchestrator.py      # Central dispatcher — routes to specialized agents
│   ├── intent_agent.py      # Classifies intent: question | plan | quiz
│   ├── question_agent.py    # RAG-grounded Q&A with scoped academic guardrails
│   ├── quiz_agent.py        # Quiz generation + LLM-based short-answer grading
│   ├── plan_agent.py        # Personalized multi-day study plan generation
│   └── suggest_agent.py     # Context-aware prompt suggestions
├── Knowledge/
│   ├── rag.py               # ChromaDB vector store + SentenceTransformer pipeline
│   └── memory.py            # SQLite-backed persistent student memory
└── Client/
    └── llm_client.py        # Unified LLM client (Gemini primary, Groq fallback)
```

---

## Agent Pipeline

### `IntentAgent`
Classifies every incoming message into one of three intents using a structured JSON prompt. Extracts the topic and retrieval keywords in the same call to avoid redundant LLM round-trips.

| Intent | Trigger |
|--------|---------|
| `question` | Explanation requests, concept questions, general academic queries |
| `plan` | Study schedule, revision strategy, what to study next |
| `quiz` | Practice questions, MCQs, self-testing requests |

### `QuestionAgent`
Answers academic questions grounded in the student's uploaded materials. Enforces strict scope rules — off-topic requests are rejected cleanly, not ignored. Pulls document excerpts via vector search and appends the student's memory context (studied topics, weak areas) to every prompt.

### `QuizAgent`
Generates structured quizzes (MCQ + short answer) from uploaded materials. Scales question count based on user intent (5 default, up to 10 for "comprehensive" requests). Short-answer grading is delegated to a second LLM call using a dedicated grader prompt — concept correctness, not exact string matching.

### `PlanAgent`
Creates day-by-day study plans in structured JSON. Prioritizes weak areas (failed quizzes < 60%) and avoids repeating mastered topics. Sessions are bounded to 30–90 minutes/day for realism.

### `SuggestAgent`
Generates three ready-to-send suggestion prompts (question / plan / quiz) tailored to the student's memory profile. Powers the homepage suggestion cards.

### `Orchestrator`
Single entry point for the UI. Owns all agent instances, dispatches based on intent, formats responses, scores quizzes, and manages memory writes.

---

## Knowledge Layer

### RAG Pipeline (`rag.py`)

| Component | Detail |
|-----------|--------|
| Embedder | `all-MiniLM-L6-v2` via SentenceTransformers |
| Vector Store | ChromaDB (persistent, cosine similarity) |
| Chunking | 500-char chunks, 80-char overlap |
| Retrieval | Top-K cosine nearest neighbors (default K=4) |
| Input Formats | `.pdf` (PyPDF2) and `.txt` |

Documents are content-addressed by MD5 hash — re-uploading the same file performs an upsert, not a duplicate insert.

### Memory (`memory.py`)

SQLite database with four tables:

| Table | Purpose |
|-------|---------|
| `topics` | Logs every studied topic with timestamp |
| `results` | Stores quiz scores, totals, and full quiz data JSON |
| `weakness` | Tracks topics where score < 60% — increments on repeated failure |
| `plans` | Persists generated study plans for replay |

Memory is read at every agent call — it shapes quiz focus, plan priorities, and suggestion relevance over time.

---

## LLM Client (`llm_client.py`)

Dual-backend client with automatic fallback:

```
Primary:  Google Gemini  (configurable model via config.json)
Fallback: Groq           (if Gemini errors or is unset)
```

Model selection is driven by `config.json`:

```json
{
  "used": "gemini-1.5-flash",
  "gemini": ["gemini-1.5-flash", "gemini-1.5-pro"],
  "groq": "llama3-8b-8192"
}
```

---

## UI Features

- **Chat interface** — full history, role-badged messages, type-aware rendering
- **Active quiz mode** — radio (MCQ) + text area (short answer) inline in chat; input locked during quiz
- **Quiz replay** — view any previously submitted quiz and its result from the sidebar
- **Plan replay** — re-display any saved study plan in formatted Markdown
- **Sidebar memory panel** — studied topics, weakness heatmap, quiz history, plan history
- **Document ingestion** — upload PDF/TXT, view indexed sources and chunk count
- **Suggestion cards** — homepage shortcuts generated from student memory profile
- **New Chat / Delete Memory** — session reset and full data wipe with one click

---

## Setup

### 1. Install dependencies

```bash
pip install streamlit google-generativeai groq chromadb sentence-transformers PyPDF2 python-dotenv
```

### 2. Configure environment

```bash
# .env
GEMINI_API_KEY=your_gemini_key
GROQ_API_KEY=your_groq_key
```

### 3. Configure model

```json
// config.json
{
  "used": "gemini-1.5-flash",
  "gemini": ["gemini-1.5-flash", "gemini-1.5-pro"],
  "groq": "llama3-8b-8192"
}
```

### 4. Run

```bash
streamlit run Main.py
```

---

## Data Layout

```
Data/
├── memory.db          # SQLite — topics, results, weakness, plans
└── chroma/            # ChromaDB persistent vector index
```

Both are created automatically on first run. `Delete Memory` in the UI wipes both.

---

## Design Decisions

**Why RAG over pure LLM?**
Answers are grounded in the student's actual course materials. The model can't hallucinate content that isn't in the uploaded documents — if the excerpts don't cover the question, it falls back to general knowledge and marks it explicitly.

**Why SQLite for memory?**
Zero-dependency persistence. The memory schema is simple, query patterns are predictable, and the whole database is a single portable file — appropriate for a single-user study tool.

**Why a separate grader prompt for short answers?**
String matching on free-text answers is unreliable. Delegating grading to a second LLM call with a focused prompt ("did they grasp the core concept?") produces fair results without requiring normalized expected answers.

**Why Gemini + Groq fallback?**
Gemini offers strong performance on structured JSON generation tasks. Groq provides low-latency inference as a fallback. The dual-backend pattern makes the system robust to API quota errors without manual intervention.
