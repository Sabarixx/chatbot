import sys
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from langchain_classic.memory import ConversationBufferMemory

# Add parent to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from models.eligibility_schema import UserProfile
from services.nlu_service import parse_user_intent
from services.eligibility_engine import load_schemes, check_eligibility
from ingestion.embedder import search_schemes
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)
router = APIRouter()

# ─── Request/Response Models ─────────────────────────────────────────────────

class ChatRequest(BaseModel):
    question: str
    session_id: Optional[str] = "default"
    mode: Optional[str] = "auto"
    user_profile: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    answer: str
    citations: List[Dict[str, Any]] = []
    mode_used: str  # "eligibility_check" | "eligibility_clarify" | "rag" | "greeting"
    chunks_found: int = 0
    eligibility_result: Optional[Dict[str, Any]] = None
    user_profile: Optional[Dict[str, Any]] = None

# In-memory stores
session_memories = {}
session_profiles = {}

# ─── Smart Greetings Helper ─────────────────────────────────────────────────

def generate_greeting(question: str) -> str:
    """Generates a warm greeting using Groq."""
    if not GROQ_API_KEY:
        return "Hello! I am your Public Service Assistant. How can I help you check eligibility or learn about government schemes today?"
        
    client = Groq(api_key=GROQ_API_KEY)
    prompt = f"""You are the friendly AI Government Public Service Assistant.
    Greet the user warmly in a helpful tone. Mention that you can help check eligibility for schemes like PM-KISAN, Post Matric Scholarship, Ladli Behna, PMJDY, and Mahila Samman, or answer questions about them.
    Keep the response under 3 sentences. Do not mention technical terms or databases.
    
    User said: "{question}"
    Greeting:"""
    try:
        completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=GROQ_MODEL
        )
        return completion.choices[0].message.content.strip()
    except Exception as e:
        logger.error(f"Error in generate_greeting: {e}")
        return "Hello! I am your Public Service Assistant. I can help check eligibility or answer questions about government schemes. How can I assist you today?"

# ─── Chat Endpoint ─────────────────────────────────────────────────────────

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    question = request.question.strip()
    session_id = request.session_id or "default"
    
    # Initialize profile for session
    if session_id not in session_profiles:
        session_profiles[session_id] = UserProfile()
    profile = session_profiles[session_id]

    # Sync profile from frontend if provided
    if request.user_profile:
        for field in ["age", "income", "category", "state", "occupation", "gender"]:
            val = request.user_profile.get(field)
            if val is None or val == "":
                setattr(profile, field, None)
            else:
                if field == "age":
                    try:
                        profile.age = int(val)
                    except:
                        setattr(profile, field, None)
                elif field == "income":
                    try:
                        profile.income = float(val)
                    except:
                        setattr(profile, field, None)
                else:
                    setattr(profile, field, str(val))
        session_profiles[session_id] = profile

    if not question:
        return ChatResponse(
            answer="Please enter a question or say something.",
            mode_used="none",
            user_profile=session_profiles.get(session_id, UserProfile()).dict()
        )
        
    # Check for greetings
    greetings = {"hi", "hello", "hey", "greetings", "yo", "namaste", "good morning", "good afternoon", "good evening"}
    clean_q = "".join(c for c in question.lower() if c.isalnum() or c.isspace()).strip()
    
    if clean_q in greetings or clean_q.startswith(("who are you", "what is your name", "help me", "how are you")):
        greeting_text = generate_greeting(question)
        return ChatResponse(
            answer=greeting_text,
            mode_used="greeting",
            user_profile=session_profiles.get(session_id, UserProfile()).dict()
        )

    # Initialize memory
    if session_id not in session_memories:
        session_memories[session_id] = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )
    memory = session_memories[session_id]
    chat_history = memory.load_memory_variables({})["chat_history"]
    
    # Build history string
    history_str = ""
    for msg in chat_history:
        role = "Human" if msg.type == "human" else "AI"
        history_str += f"{role}: {msg.content}\n"
        
    # ── Phase 1: NLU Intent Routing ──
    nlu_res = parse_user_intent(question, history_str)
    is_eligibility = nlu_res.get("is_eligibility_query", False)
    inquired_scheme_id = nlu_res.get("inquired_scheme_id")
    extracted_fields = nlu_res.get("extracted_profile", {})
    
    # Get current session profile
    if session_id not in session_profiles:
        session_profiles[session_id] = UserProfile()
    profile = session_profiles[session_id]
    
    # Merge newly extracted entities into session profile
    for field, val in extracted_fields.items():
        if val is not None:
            setattr(profile, field, val)
    session_profiles[session_id] = profile
    
    if is_eligibility:
        # Load all schemes
        schemes = load_schemes()
        
        # Run eligibility engine
        engine_res = check_eligibility(profile, schemes)
        
        # If inquiring about a specific scheme
        target_scheme_id = inquired_scheme_id
        if target_scheme_id and target_scheme_id != "all":
            # Find the specific scheme result
            match_elig = [s for s in engine_res.eligible_schemes if s.scheme_id == target_scheme_id]
            match_inelig = [s for s in engine_res.ineligible_schemes if s.scheme_id == target_scheme_id]
            match_missing = [s for s in engine_res.missing_info_schemes if s.scheme_id == target_scheme_id]
            
            if match_inelig:
                res_obj = match_inelig[0]
                status = "not_eligible"
            elif match_missing:
                res_obj = match_missing[0]
                status = "missing_info"
            elif match_elig:
                res_obj = match_elig[0]
                status = "eligible"
            else:
                # Scheme ID not found in database, fallback to check all
                res_obj = None
                status = "unknown"
        else:
            res_obj = None
            status = "all"
            
        # Handle "missing_info" case
        # If specific scheme is missing info, OR if they check "all" and we have candidate schemes with missing info
        if status == "missing_info" and res_obj:
            missing_fields = res_obj.missing_fields
            # Generate a clarifying question using Groq
            client = Groq(api_key=GROQ_API_KEY)
            prompt = f"""You are a government assistant.
            The user wants to check eligibility for '{res_obj.scheme_name}'.
            Here is the profile details we have so far: {profile.dict()}
            We are missing the following fields: {missing_fields}.
            
            Ask the user a clarifying question to collect these missing fields.
            Be polite, friendly, and natural. If they asked in Hindi, ask in Hindi, otherwise English.
            Ask ONLY for the missing fields. Do not explain the scheme yet. Keep it under 2 sentences.
            """
            try:
                completion = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=GROQ_MODEL
                )
                bot_answer = completion.choices[0].message.content.strip()
            except Exception as e:
                logger.error(f"Error generating clarifying question: {e}")
                fields_str = ", ".join(missing_fields)
                bot_answer = f"To check your eligibility for {res_obj.scheme_name}, could you please provide your: {fields_str}?"
                
            # Save response to memory
            memory.save_context({"input": question}, {"answer": bot_answer})
            
            return ChatResponse(
                answer=bot_answer,
                mode_used="eligibility_clarify",
                eligibility_result={
                    "status": "missing_info",
                    "scheme_id": res_obj.scheme_id,
                    "scheme_name": res_obj.scheme_name,
                    "missing_fields": missing_fields,
                    "reasons": res_obj.reasons
                },
                user_profile=profile.dict()
            )
            
        # Handle "eligible" or "not_eligible" for specific scheme
        elif (status == "eligible" or status == "not_eligible") and res_obj:
            client = Groq(api_key=GROQ_API_KEY)
            prompt = f"""You are a government assistant.
            The user checked eligibility for '{res_obj.scheme_name}'.
            Result: Status is '{status}'.
            Reasons/Details: {res_obj.reasons}
            Required Documents: {res_obj.required_documents}
            Application Steps: {res_obj.application_steps}
            
            Summarize these results for the user in a clear, friendly manner. 
            If eligible, congratulate them and list key documents and steps.
            If ineligible, explain the reasons clearly and suggest they check other schemes.
            Write in the language matching the user's query. Keep it concise (3-4 sentences max).
            """
            try:
                completion = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=GROQ_MODEL
                )
                bot_answer = completion.choices[0].message.content.strip()
            except Exception as e:
                logger.error(f"Error summarizing eligibility check: {e}")
                if status == "eligible":
                    bot_answer = f"You are eligible for {res_obj.scheme_name}! Required documents: {', '.join(res_obj.required_documents)}."
                else:
                    bot_answer = f"I'm sorry, you are not eligible for {res_obj.scheme_name}. Reasons: {', '.join(res_obj.reasons)}."
            
            memory.save_context({"input": question}, {"answer": bot_answer})
            
            return ChatResponse(
                answer=bot_answer,
                mode_used="eligibility_check",
                eligibility_result=res_obj.dict(),
                user_profile=profile.dict()
            )
            
        # Handle "all" schemes checking
        else:
            # Generate a summary of all schemes
            client = Groq(api_key=GROQ_API_KEY)
            
            # Format list of results
            elig_list = [s.scheme_name for s in engine_res.eligible_schemes]
            inelig_list = [(s.scheme_name, s.reasons) for s in engine_res.ineligible_schemes]
            missing_list = [(s.scheme_name, s.missing_fields) for s in engine_res.missing_info_schemes]
            
            prompt = f"""You are a government assistant.
            The user is checking their eligibility for all schemes.
            Their profile: {profile.dict()}
            Eligible schemes: {elig_list}
            Ineligible schemes (with reasons): {inelig_list}
            Missing info schemes (with missing fields): {missing_list}
            
            Provide a short conversational summary (3-4 sentences max) of their eligible schemes, why they are ineligible for others, and what details are needed to check the rest.
            Write in the matching language.
            """
            try:
                completion = client.chat.completions.create(
                    messages=[{"role": "user", "content": prompt}],
                    model=GROQ_MODEL
                )
                bot_answer = completion.choices[0].message.content.strip()
            except Exception as e:
                logger.error(f"Error generating all-scheme summary: {e}")
                bot_answer = f"Based on your profile, you are eligible for: {', '.join(elig_list) if elig_list else 'none'}. We need more information for: {', '.join([s[0] for s in missing_list]) if missing_list else 'none'}."
            
            # Use the first missing scheme for structured payload if any
            first_missing = engine_res.missing_info_schemes[0].dict() if engine_res.missing_info_schemes else None
            
            memory.save_context({"input": question}, {"answer": bot_answer})
            
            # Return list of results in a structured format
            return ChatResponse(
                answer=bot_answer,
                mode_used="eligibility_check",
                eligibility_result={
                    "status": "all_results",
                    "eligible": [s.dict() for s in engine_res.eligible_schemes],
                    "ineligible": [s.dict() for s in engine_res.ineligible_schemes],
                    "missing_info": [s.dict() for s in engine_res.missing_info_schemes]
                },
                user_profile=profile.dict()
            )

    # ── Phase 2: General Schemes RAG Fallback ──
    else:
        # Search collection
        chunks = search_schemes(question, top_k=4)
        
        # Build context string
        context_str = ""
        for i, chunk in enumerate(chunks, 1):
            source = chunk["metadata"].get("source", "Government Guidelines")
            context_str += f"\n--- Source {i}: {source} ---\n{chunk['text']}\n"
            
        client = Groq(api_key=GROQ_API_KEY)
        system_prompt = """You are an AI assistant helping citizens learn about government schemes in India.
        Answer the user's question using ONLY the provided textbook/scheme context below.
        If you don't know or if the answer is not in the context, say: "I couldn't find this information in the official scheme documents. Please consult the official website or help desk."
        Do NOT invent facts or details. Stay completely factual to the context. Keep the answer clear and easy to read.
        """
        
        prompt = f"""{system_prompt}
        
        CONTEXT FROM OFFICIAL DOCUMENTS:
        {context_str}
        
        USER'S QUESTION: {question}
        
        ANSWER:"""
        
        try:
            completion = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model=GROQ_MODEL
            )
            bot_answer = completion.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Error in RAG Groq completion: {e}")
            bot_answer = f"Error generating answer: {str(e)}"
            
        # Format citations
        citations = []
        for chunk in chunks:
            citations.append({
                "source_file": chunk["metadata"].get("source", "Scheme Document"),
                "relevance_score": chunk.get("score", 0)
            })
            
        memory.save_context({"input": question}, {"answer": bot_answer})
        
        return ChatResponse(
            answer=bot_answer,
            citations=citations,
            mode_used="rag",
            chunks_found=len(chunks),
            user_profile=profile.dict()
        )
