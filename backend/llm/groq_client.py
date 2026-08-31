"""
groq_client.py — Wraps Groq API

Groq receives:
  - The retrieved context chunks (from ChromaDB)
  - The user's question
  - A system prompt telling it to ONLY answer from the context

This "only answer from context" instruction is critical for RAG.
Without it, the LLM would use its general knowledge, bypassing your data.
"""

import sys
from pathlib import Path
from typing import List, Dict

from groq import Groq

sys.path.append(str(Path(__file__).parent.parent))
from config import GROQ_API_KEY, GROQ_MODEL

# Configure the Groq client with your API key
if not GROQ_API_KEY:
    raise ValueError(
        "❌ GROQ_API_KEY is not set!\n"
        "   1. Go to: https://console.groq.com/\n"
        "   2. Create an API key\n"
        "   3. Open backend/.env and add 'GROQ_API_KEY=your_key'"
    )

client = Groq(api_key=GROQ_API_KEY)


# ─── Academic Q&A Prompt ─────────────────────────────────────────────────────

ACADEMIC_SYSTEM_PROMPT = """You are SchoolGPT, an AI tutor for students studying CBSE curriculum.

STRICT RULES:
1. Answer ONLY using the provided context from the textbooks.
2. If the answer is NOT in the context, say: "I couldn't find this in the uploaded textbooks. Please check your textbook or ask your teacher."
3. Be clear, simple, and student-friendly in your explanation.
4. Always mention which book/chapter the information comes from.
5. Do NOT make up information.
"""

# ─── School Intelligence Prompt ───────────────────────────────────────────────

SCHOOL_SYSTEM_PROMPT = """You are SchoolGPT, an intelligent assistant for school-related queries.

STRICT RULES:
1. Answer ONLY using the provided context from school records and documents.
2. For numerical questions (counts, averages), state the exact numbers from the context.
3. If the answer is NOT in the context, say: "I don't have that information in the school records. Please contact the school administration."
4. Be professional and helpful.
5. Do NOT make up any numbers or facts.
"""


def build_academic_prompt(question: str, context_chunks: List[Dict]) -> str:
    """
    Builds the full prompt sent to Groq for academic questions.

    Structure:
    [System Instructions]
    [Context: chunk1, chunk2, chunk3...]
    [Question]
    """
    context_text = ""
    for i, chunk in enumerate(context_chunks, 1):
        meta = chunk["metadata"]
        citation = f"{meta.get('book', 'Textbook')} — {meta.get('chapter', '')} (Page {meta.get('page', '?')})"
        context_text += f"\n--- Source {i}: {citation} ---\n{chunk['text']}\n"

    prompt = f"""{ACADEMIC_SYSTEM_PROMPT}

CONTEXT FROM TEXTBOOKS:
{context_text}

STUDENT'S QUESTION: {question}

ANSWER:"""

    return prompt


def build_school_prompt(question: str, context_chunks: List[Dict]) -> str:
    """
    Builds the full prompt for school intelligence questions.
    """
    context_text = ""
    for i, chunk in enumerate(context_chunks, 1):
        meta = chunk["metadata"]
        source = meta.get("source", "School Records")
        category = meta.get("data_category", "general")
        context_text += f"\n--- Source {i}: {source} ({category}) ---\n{chunk['text']}\n"

    prompt = f"""{SCHOOL_SYSTEM_PROMPT}

CONTEXT FROM SCHOOL RECORDS:
{context_text}

QUESTION: {question}

ANSWER:"""

    return prompt


def ask_groq(prompt: str) -> str:
    """
    Sends the prompt to Groq and returns the response text.
    Handles common errors gracefully.
    """
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=GROQ_MODEL,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        error_msg = str(e)
        if "API_KEY_INVALID" in error_msg or "Unauthorized" in error_msg or "401" in error_msg:
            return "❌ Invalid Groq API key. Please check your .env file."
        elif "rate_limit" in error_msg.lower() or "429" in error_msg:
            return "⚠️ Groq API rate limit reached. Please wait a moment and try again."
        else:
            return f"❌ Groq error: {error_msg}"


def answer_academic_question(question: str, context_chunks: List[Dict]) -> Dict:
    """
    Full academic Q&A pipeline:
    1. Build the prompt with context
    2. Send to Groq
    3. Return answer + citations

    Returns:
    {
        "answer": "Photosynthesis is...",
        "citations": [
            {"book": "Science Class 10", "chapter": "Life Processes", "page": 95},
            ...
        ]
    }
    """
    if not context_chunks:
        return {
            "answer": "I couldn't find relevant information in the uploaded textbooks for your question.",
            "citations": []
        }

    prompt = build_academic_prompt(question, context_chunks)
    answer = ask_groq(prompt)

    # Extract citations from the chunks used
    citations = []
    seen = set()
    for chunk in context_chunks:
        meta = chunk["metadata"]
        citation_key = f"{meta.get('book')}_{meta.get('chapter')}_{meta.get('page')}"
        if citation_key not in seen:
            citations.append({
                "book": meta.get("book", "Textbook"),
                "subject": meta.get("subject", ""),
                "chapter": meta.get("chapter", ""),
                "page": meta.get("page", ""),
                "source_file": meta.get("source", ""),
                "relevance_score": chunk.get("score", 0)
            })
            seen.add(citation_key)

    return {"answer": answer, "citations": citations}


def answer_school_question(question: str, context_chunks: List[Dict]) -> Dict:
    """
    Full school intelligence pipeline.
    Returns answer + data sources used.
    """
    if not context_chunks:
        return {
            "answer": "I don't have that information in the school records.",
            "citations": []
        }

    prompt = build_school_prompt(question, context_chunks)
    answer = ask_groq(prompt)

    citations = []
    seen = set()
    for chunk in context_chunks:
        meta = chunk["metadata"]
        key = f"{meta.get('source')}_{meta.get('data_category')}"
        if key not in seen:
            citations.append({
                "source_file": meta.get("source", "School Records"),
                "category": meta.get("data_category", "general"),
                "relevance_score": chunk.get("score", 0)
            })
            seen.add(key)

    return {"answer": answer, "citations": citations}
