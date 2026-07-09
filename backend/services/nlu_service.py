import json
import logging
from typing import Dict, Any, Optional
from groq import Groq
from config import GROQ_API_KEY, GROQ_MODEL

logger = logging.getLogger(__name__)

# System prompt for Groq JSON parser
NLU_SYSTEM_PROMPT = """You are the NLU parser for a Government Scheme Assistant.
Analyze the user's latest message and the conversation history, and extract structural information.
Determine if the user is checking eligibility or answering a clarifying question about eligibility.
If they are, set `is_eligibility_query` to true.

Standardize values for:
- `category`: "General", "OBC", "SC", "ST"
- `gender`: "Male", "Female", "Other"
- `state`: Name of Indian state (e.g. "MP" -> "Madhya Pradesh", "UP" -> "Uttar Pradesh")
- `occupation`: Standard occupation (e.g., "Farmer", "Student", "Unemployed", "Business")
- `income`: Annual income in Rupees. Convert monthly to annual (e.g., "10,000 per month" -> 120000.0). Convert lakhs (e.g. "1.5 lakhs" -> 150000.0).

Return ONLY a JSON object with this exact schema (no markers, no markdown blocks, no prefix):
{
  "is_eligibility_query": bool,
  "inquired_scheme_id": "pm_kisan" | "pmjdy" | "post_matric_scholarship" | "mahila_samman" | "ladli_behna" | "all" | null,
  "extracted_profile": {
    "age": int | null,
    "income": float | null,
    "category": "General" | "OBC" | "SC" | "ST" | null,
    "state": string | null,
    "occupation": string | null,
    "gender": "Male" | "Female" | "Other" | null
  }
}
"""

def parse_user_intent(message: str, chat_history: str = "") -> Dict[str, Any]:
    """
    Parses user input using Groq LLM to extract intent, scheme reference, and profile variables.
    """
    if not GROQ_API_KEY:
        logger.warning("GROQ_API_KEY is not set. NLU parser will return default empty parsing.")
        return {
            "is_eligibility_query": False,
            "inquired_scheme_id": None,
            "extracted_profile": {}
        }
        
    client = Groq(api_key=GROQ_API_KEY)
    
    prompt = f"Chat History:\n{chat_history}\n\nUser Message: {message}\n\nParse JSON:"
    
    try:
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": NLU_SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            model=GROQ_MODEL,
            response_format={"type": "json_object"}
        )
        content = completion.choices[0].message.content.strip()
        result = json.loads(content)
        return result
    except Exception as e:
        logger.error(f"Error in parse_user_intent: {e}")
        # Return fallback values
        return {
            "is_eligibility_query": False,
            "inquired_scheme_id": None,
            "extracted_profile": {}
        }
