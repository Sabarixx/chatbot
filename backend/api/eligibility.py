import sys
from pathlib import Path

# Add parent to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from fastapi import APIRouter, HTTPException
from models.eligibility_schema import UserProfile, EligibilityCheckResponse
from services.eligibility_engine import load_schemes, check_eligibility

router = APIRouter()

@router.post("/eligibility/check", response_model=EligibilityCheckResponse)
def check_user_eligibility(profile: UserProfile):
    """
    Directly checks user eligibility against all configured government schemes.
    Useful for profile dashboard forms and manual matching.
    """
    try:
        schemes = load_schemes()
        if not schemes:
            raise HTTPException(status_code=504, detail="Schemes database is empty or not loaded.")
        
        result = check_eligibility(profile, schemes)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal eligibility evaluation error: {str(e)}")
