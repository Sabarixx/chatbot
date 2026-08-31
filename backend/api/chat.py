"""
chat.py — The main chat API endpoint

POST /api/chat
Request:  { "question": "What is photosynthesis?", "mode": "auto" }
Response: { "answer": "...", "citations": [...], "mode_used": "academic" }

mode can be:
  "auto"     → automatically detect academic vs school question (default)
  "academic" → force search in textbooks
  "school"   → force search in school data
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

from langchain_groq import ChatGroq
from langchain_classic.chains import ConversationalRetrievalChain
from langchain_classic.memory import ConversationBufferMemory
from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from ingestion.embedder import search_academic, search_school, get_collection_stats
from llm.groq_client import answer_academic_question, answer_school_question, ACADEMIC_SYSTEM_PROMPT, SCHOOL_SYSTEM_PROMPT
from config import TOP_K_RESULTS, GROQ_API_KEY, GROQ_MODEL

router = APIRouter()


# ─── Request/Response Models ─────────────────────────────────────────────────

class ChatRequest(BaseModel):
    question: str
    mode: Optional[str] = "auto"  # "auto", "academic", or "school"
    session_id: Optional[str] = "default"

class CitationModel(BaseModel):
    book: Optional[str] = None
    subject: Optional[str] = None
    chapter: Optional[str] = None
    page: Optional[str] = None
    source_file: Optional[str] = None
    category: Optional[str] = None
    relevance_score: Optional[float] = None

class ChatResponse(BaseModel):
    answer: str
    citations: list
    mode_used: str
    chunks_found: int


# ─── Smart Router: detect question type ──────────────────────────────────────

# Keywords that suggest an academic question
ACADEMIC_KEYWORDS = [
    "what is", "explain", "define", "how does", "why does", "what are",
    "describe", "chapter", "class", "subject", "science", "math", "maths",
    "english", "history", "geography", "biology", "chemistry", "physics",
    "formula", "equation", "theory", "process", "reaction", "photosynthesis",
    "respiration", "cell", "atom", "force", "energy", "current", "voltage",
    "poem", "grammar", "novel", "author"
]

# Keywords that suggest a school intelligence question
SCHOOL_KEYWORDS = [
    "students", "scored", "marks", "fee", "fees", "school", "performance",
    "sports", "staff", "teacher", "coach", "principal", "pass", "fail",
    "above", "below", "average", "total", "how many", "count", "percentage",
    "grade", "rank", "result", "achievement", "facility", "facilities",
    "bus", "transport", "admission", "scholarship"
]


def detect_mode(question: str) -> str:
    """
    Detects whether a question is academic or school-related.

    Strategy: count keyword matches for each category.
    The category with more matches wins.
    If tie or unclear → default to "academic" (safer for students).
    """
    q_lower = question.lower()

    academic_score = sum(1 for kw in ACADEMIC_KEYWORDS if kw in q_lower)
    school_score = sum(1 for kw in SCHOOL_KEYWORDS if kw in q_lower)

    if school_score > academic_score:
        return "school"
    else:
        return "academic"


# ─── LangChain Components & Globals ──────────────────────────────────────────

# Initialize LLM
llm = ChatGroq(api_key=GROQ_API_KEY, model_name=GROQ_MODEL)

# Session memory store
session_memories = {}

class SchoolGPTRetriever(BaseRetriever):
    mode: str
    top_k: int
    
    def _get_relevant_documents(self, query: str, *, run_manager=None):
        if self.mode == "academic":
            chunks = search_academic(query, top_k=self.top_k)
            docs = []
            for i, chunk in enumerate(chunks, 1):
                meta = chunk["metadata"].copy()
                meta["score"] = chunk.get("score", None)
                citation = f"{meta.get('book', 'Textbook')} — {meta.get('chapter', '')} (Page {meta.get('page', '?')})"
                text_with_source = f"--- Source {i}: {citation} ---\n{chunk['text']}"
                docs.append(Document(page_content=text_with_source, metadata=meta))
            return docs
        else:
            chunks = search_school(query, top_k=self.top_k)
            docs = []
            for i, chunk in enumerate(chunks, 1):
                meta = chunk["metadata"].copy()
                meta["score"] = chunk.get("score", None)
                source = meta.get("source", "School Records")
                category = meta.get("data_category", "general")
                text_with_source = f"--- Source {i}: {source} ({category}) ---\n{chunk['text']}"
                docs.append(Document(page_content=text_with_source, metadata=meta))
            return docs


# ─── Main Chat Endpoint ───────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Main chat endpoint. Handles both academic and school questions.
    """
    question = request.question.strip()
    session_id = request.session_id

    if not question:
        return ChatResponse(
            answer="Please enter a question.",
            citations=[],
            mode_used="none",
            chunks_found=0
        )

    # ── Handle Greetings & Casual Conversation ────────────────────────────────
    casual_greetings = {"hi", "hello", "hey", "greetings", "yo", "hola", "howdy", "good morning", "good afternoon", "good evening"}
    q_clean = "".join(c for c in question.lower() if c.isalnum() or c.isspace()).strip()
    
    if q_clean in casual_greetings or q_clean.startswith(("who are you", "what is your name", "help me", "how are you")):
        from llm.groq_client import ask_groq
        greeting_prompt = f"""You are SchoolGPT, a friendly AI school assistant. 
        Greet the student warmly and explain briefly how you can help them (studying CBSE textbooks or answering questions about school records).
        Keep it short, engaging, and under 3 sentences. Do not mention any database or technical terms.
        
        Student said: "{question}"
        
        ANSWER:"""
        answer = ask_groq(greeting_prompt)
        return ChatResponse(
            answer=answer,
            citations=[],
            mode_used="greeting",
            chunks_found=0
        )

    # Retrieve or initialize memory for the session ID
    if not session_id:
        session_id = "default"

    if session_id not in session_memories:
        session_memories[session_id] = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
    memory = session_memories[session_id]

    chat_history = memory.load_memory_variables({})["chat_history"]

    # Rephrase follow-up question to standalone using chat history before routing
    standalone_question = question
    if chat_history:
        history_str = ""
        for msg in chat_history:
            role = "Human" if msg.type == "human" else "AI"
            history_str += f"{role}: {msg.content}\n"
        
        condense_template = """Given the following conversation and a follow up question, rephrase the follow up question to be a standalone question, in its original language.

Chat History:
{chat_history}
Follow Up Input: {question}
Standalone question:"""
        condense_prompt = PromptTemplate.from_template(condense_template)
        
        rephrase_chain = condense_prompt | llm | StrOutputParser()
        try:
            standalone_question = rephrase_chain.invoke({"chat_history": history_str, "question": question}).strip()
        except Exception as e:
            # Fallback to the original question if rephrasing fails
            print(f"Error rephrasing question: {e}")

    # Run intent classification on standalone_question (or original question)
    if request.mode == "auto":
        mode = detect_mode(standalone_question)
    else:
        mode = request.mode

    # Create Retriever and Prompt Template based on determined mode
    retriever = SchoolGPTRetriever(mode=mode, top_k=TOP_K_RESULTS)

    if mode == "academic":
        prompt = PromptTemplate(
            template=f"""{ACADEMIC_SYSTEM_PROMPT}

CONTEXT FROM TEXTBOOKS:
{{context}}

STUDENT'S QUESTION: {{question}}

ANSWER:""",
            input_variables=["context", "question"]
        )
    else:  # school
        prompt = PromptTemplate(
            template=f"""{SCHOOL_SYSTEM_PROMPT}

CONTEXT FROM SCHOOL RECORDS:
{{context}}

QUESTION: {{question}}

ANSWER:""",
            input_variables=["context", "question"]
        )

    # Instantiate ConversationalRetrievalChain
    chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=retriever,
        memory=memory,
        return_source_documents=True,
        combine_docs_chain_kwargs={"prompt": prompt}
    )

    # Run chain
    response = chain.invoke({"question": question})
    answer = response["answer"]
    source_documents = response.get("source_documents", [])

    # Format citations
    citations = []
    seen = set()
    for doc in source_documents:
        meta = doc.metadata
        if mode == "academic":
            citation_key = f"{meta.get('book')}_{meta.get('chapter')}_{meta.get('page')}"
            if citation_key not in seen:
                citations.append({
                    "book": meta.get("book", "Textbook"),
                    "subject": meta.get("subject", ""),
                    "chapter": meta.get("chapter", ""),
                    "page": meta.get("page", ""),
                    "source_file": meta.get("source", ""),
                    "relevance_score": meta.get("score", 0)
                })
                seen.add(citation_key)
        else:
            key = f"{meta.get('source')}_{meta.get('data_category')}"
            if key not in seen:
                citations.append({
                    "source_file": meta.get("source", "School Records"),
                    "category": meta.get("data_category", "general"),
                    "relevance_score": meta.get("score", 0)
                })
                seen.add(key)

    return ChatResponse(
        answer=answer,
        citations=citations,
        mode_used=mode,
        chunks_found=len(source_documents)
    )


# ─── Stats Endpoint ──────────────────────────────────────────────────────────

@router.get("/stats")
def stats():
    """Returns how many chunks are stored in each ChromaDB collection."""
    collection_stats = get_collection_stats()
    return {
        "collections": collection_stats,
        "total_chunks": sum(collection_stats.values()),
        "status": "ready" if any(v > 0 for v in collection_stats.values()) else "empty"
    }
