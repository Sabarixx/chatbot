from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class UserProfile(BaseModel):
    age: Optional[int] = Field(default=None, description="Age of the user in years")
    income: Optional[float] = Field(default=None, description="Annual income in Rupees")
    category: Optional[str] = Field(default=None, description="Category (General, OBC, SC, ST)")
    state: Optional[str] = Field(default=None, description="State of residence in India")
    occupation: Optional[str] = Field(default=None, description="Occupation (e.g. Farmer, Student, Unemployed, etc.)")
    gender: Optional[str] = Field(default=None, description="Gender (Male, Female, Other)")

class SchemeCriteria(BaseModel):
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    max_income: Optional[float] = None
    categories: List[str] = Field(default=["All"])
    states: List[str] = Field(default=["All"])
    occupations: List[str] = Field(default=["All"])
    genders: List[str] = Field(default=["All"])

class Scheme(BaseModel):
    id: str
    name: str
    description: str
    criteria: SchemeCriteria
    required_documents: List[str]
    application_steps: List[str]

class SchemeEligibilityResult(BaseModel):
    scheme_id: str
    scheme_name: str
    status: str  # "eligible", "not_eligible", "missing_info"
    reasons: List[str] = []
    missing_fields: List[str] = []
    required_documents: List[str] = []
    application_steps: List[str] = []

class EligibilityCheckResponse(BaseModel):
    profile: UserProfile
    eligible_schemes: List[SchemeEligibilityResult] = []
    ineligible_schemes: List[SchemeEligibilityResult] = []
    missing_info_schemes: List[SchemeEligibilityResult] = []
