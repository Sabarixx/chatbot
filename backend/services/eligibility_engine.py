import json
from pathlib import Path
from typing import List, Dict, Any
from models.eligibility_schema import UserProfile, Scheme, SchemeEligibilityResult, EligibilityCheckResponse

# Resolve directory of schemes.json relative to backend base
BASE_DIR = Path(__file__).parent.parent
SCHEMES_FILE = BASE_DIR / "data" / "schemes.json"

def load_schemes() -> List[Scheme]:
    """Loads all government schemes from the data file."""
    if not SCHEMES_FILE.exists():
        return []
    
    with open(SCHEMES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    return [Scheme(**item) for item in data]

def check_eligibility(profile: UserProfile, schemes: List[Scheme]) -> EligibilityCheckResponse:
    """
    Evaluates a user profile against all provided schemes.
    
    Rules logic:
    - If any present profile attribute violates a criteria, the status is "not_eligible".
    - If no checks fail but some required attributes are missing, the status is "missing_info".
    - If all criteria match and no required criteria fields are missing, status is "eligible".
    """
    eligible_schemes = []
    ineligible_schemes = []
    missing_info_schemes = []
    
    for scheme in schemes:
        criteria = scheme.criteria
        reasons = []
        missing_fields = []
        is_ineligible = False
        
        # 1. Check Age
        # If age is not set, check if the scheme actually has an age restriction that isn't the default (0-120)
        if profile.age is not None:
            min_age = criteria.min_age or 0
            max_age = criteria.max_age or 120
            if not (min_age <= profile.age <= max_age):
                is_ineligible = True
                reasons.append(f"Age {profile.age} is outside the allowed range of {min_age} to {max_age} years.")
        else:
            # Only count age as missing if it has non-default bounds
            if (criteria.min_age is not None and criteria.min_age > 0) or (criteria.max_age is not None and criteria.max_age < 120):
                missing_fields.append("age")
                
        # 2. Check Income
        if profile.income is not None:
            if criteria.max_income is not None:
                if profile.income > criteria.max_income:
                    is_ineligible = True
                    reasons.append(f"Annual income Rs {profile.income:.2f} exceeds the maximum limit of Rs {criteria.max_income:.2f}.")
        else:
            if criteria.max_income is not None:
                missing_fields.append("income")
                
        # 3. Check Category
        if profile.category is not None:
            if "All" not in criteria.categories and len(criteria.categories) > 0:
                categories_lower = [c.lower() for c in criteria.categories]
                if profile.category.lower() not in categories_lower:
                    is_ineligible = True
                    reasons.append(f"Category '{profile.category}' is not eligible. Eligible: {', '.join(criteria.categories)}.")
        else:
            if "All" not in criteria.categories and len(criteria.categories) > 0:
                missing_fields.append("category")
                
        # 4. Check State
        if profile.state is not None:
            if "All" not in criteria.states and len(criteria.states) > 0:
                states_lower = [s.lower() for s in criteria.states]
                if profile.state.lower() not in states_lower:
                    is_ineligible = True
                    reasons.append(f"State of residence '{profile.state}' is not eligible. Eligible: {', '.join(criteria.states)}.")
        else:
            if "All" not in criteria.states and len(criteria.states) > 0:
                missing_fields.append("state")
                
        # 5. Check Occupation
        if profile.occupation is not None:
            if "All" not in criteria.occupations and len(criteria.occupations) > 0:
                occupations_lower = [o.lower() for o in criteria.occupations]
                if profile.occupation.lower() not in occupations_lower:
                    is_ineligible = True
                    reasons.append(f"Occupation '{profile.occupation}' is not eligible. Eligible: {', '.join(criteria.occupations)}.")
        else:
            if "All" not in criteria.occupations and len(criteria.occupations) > 0:
                missing_fields.append("occupation")
                
        # 6. Check Gender
        if profile.gender is not None:
            if "All" not in criteria.genders and len(criteria.genders) > 0:
                genders_lower = [g.lower() for g in criteria.genders]
                if profile.gender.lower() not in genders_lower:
                    is_ineligible = True
                    reasons.append(f"Gender '{profile.gender}' is not eligible. Eligible: {', '.join(criteria.genders)}.")
        else:
            if "All" not in criteria.genders and len(criteria.genders) > 0:
                missing_fields.append("gender")
                
        # Classify the outcome
        if is_ineligible:
            result = SchemeEligibilityResult(
                scheme_id=scheme.id,
                scheme_name=scheme.name,
                status="not_eligible",
                reasons=reasons,
                missing_fields=[],
                required_documents=[],
                application_steps=[]
            )
            ineligible_schemes.append(result)
        elif len(missing_fields) > 0:
            result = SchemeEligibilityResult(
                scheme_id=scheme.id,
                scheme_name=scheme.name,
                status="missing_info",
                reasons=[f"Missing information for check: {', '.join(missing_fields)}."],
                missing_fields=missing_fields,
                required_documents=[],
                application_steps=[]
            )
            missing_info_schemes.append(result)
        else:
            result = SchemeEligibilityResult(
                scheme_id=scheme.id,
                scheme_name=scheme.name,
                status="eligible",
                reasons=["Meets all eligibility criteria."],
                missing_fields=[],
                required_documents=scheme.required_documents,
                application_steps=scheme.application_steps
            )
            eligible_schemes.append(result)
            
    return EligibilityCheckResponse(
        profile=profile,
        eligible_schemes=eligible_schemes,
        ineligible_schemes=ineligible_schemes,
        missing_info_schemes=missing_info_schemes
    )
