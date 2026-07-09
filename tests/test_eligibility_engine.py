import sys
from pathlib import Path
import unittest

# Adjust Python path to import backend modules correctly
BACKEND_DIR = Path(__file__).parent.parent / "backend"
sys.path.append(str(BACKEND_DIR))

from models.eligibility_schema import UserProfile, Scheme, SchemeCriteria
from services.eligibility_engine import check_eligibility

class TestEligibilityEngine(unittest.TestCase):
    
    def setUp(self):
        # Create standard test schemes
        self.scheme_pm_kisan = Scheme(
            id="pm_kisan",
            name="PM-KISAN",
            description="Scheme for farmers",
            criteria=SchemeCriteria(
                min_age=18,
                max_age=120,
                max_income=300000.0,
                categories=["All"],
                states=["All"],
                occupations=["Farmer"],
                genders=["All"]
            ),
            required_documents=["Land doc", "Aadhaar"],
            application_steps=["Step 1", "Step 2"]
        )
        
        self.scheme_post_matric = Scheme(
            id="post_matric",
            name="Post Matric Scholarship",
            description="Scholarship for students",
            criteria=SchemeCriteria(
                min_age=15,
                max_age=30,
                max_income=250000.0,
                categories=["OBC", "SC", "ST"],
                states=["All"],
                occupations=["Student"],
                genders=["All"]
            ),
            required_documents=["Caste doc", "Marksheet"],
            application_steps=["Step A", "Step B"]
        )
        
        self.scheme_mahila = Scheme(
            id="mahila_samman",
            name="Mahila Samman Savings",
            description="Savings for women",
            criteria=SchemeCriteria(
                min_age=0,
                max_age=120,
                max_income=None,
                categories=["All"],
                states=["All"],
                occupations=["All"],
                genders=["Female"]
            ),
            required_documents=["PAN"],
            application_steps=["Go to Post Office"]
        )
        
        self.schemes_list = [self.scheme_pm_kisan, self.scheme_post_matric, self.scheme_mahila]

    def test_complete_eligible_pm_kisan(self):
        # User: 35yo, 120k income, General, Maharashtra, Farmer, Male
        profile = UserProfile(
            age=35,
            income=120000.0,
            category="General",
            state="Maharashtra",
            occupation="Farmer",
            gender="Male"
        )
        
        res = check_eligibility(profile, self.schemes_list)
        
        # Should be eligible for PM-KISAN
        eligible_ids = [s.scheme_id for s in res.eligible_schemes]
        self.assertIn("pm_kisan", eligible_ids)
        
        # Verify document & steps are populated
        pm_kisan_res = [s for s in res.eligible_schemes if s.scheme_id == "pm_kisan"][0]
        self.assertEqual(pm_kisan_res.required_documents, ["Land doc", "Aadhaar"])
        self.assertEqual(pm_kisan_res.application_steps, ["Step 1", "Step 2"])

    def test_boundary_age_min(self):
        # PM-KISAN min age is 18. Let's test a farmer of age 18.
        profile = UserProfile(
            age=18,
            income=100000.0,
            category="OBC",
            state="Delhi",
            occupation="Farmer",
            gender="Male"
        )
        
        res = check_eligibility(profile, self.schemes_list)
        eligible_ids = [s.scheme_id for s in res.eligible_schemes]
        self.assertIn("pm_kisan", eligible_ids)
        
        # Test farmer of age 17 (should be ineligible)
        profile_underage = UserProfile(
            age=17,
            income=100000.0,
            category="OBC",
            state="Delhi",
            occupation="Farmer",
            gender="Male"
        )
        res_underage = check_eligibility(profile_underage, self.schemes_list)
        ineligible_ids = [s.scheme_id for s in res_underage.ineligible_schemes]
        self.assertIn("pm_kisan", ineligible_ids)
        
        # Check reasons
        pm_kisan_inelig = [s for s in res_underage.ineligible_schemes if s.scheme_id == "pm_kisan"][0]
        self.assertTrue(any("Age 17" in r for r in pm_kisan_inelig.reasons))

    def test_boundary_income_max(self):
        # PM-KISAN max income is 300,000. Let's test 300,000.
        profile = UserProfile(
            age=40,
            income=300000.0,
            category="SC",
            state="Bihar",
            occupation="Farmer",
            gender="Female"
        )
        res = check_eligibility(profile, self.schemes_list)
        eligible_ids = [s.scheme_id for s in res.eligible_schemes]
        self.assertIn("pm_kisan", eligible_ids)
        
        # Test income 300,000.01 (should be ineligible)
        profile_overlimit = UserProfile(
            age=40,
            income=300000.01,
            category="SC",
            state="Bihar",
            occupation="Farmer",
            gender="Female"
        )
        res_over = check_eligibility(profile_overlimit, self.schemes_list)
        ineligible_ids = [s.scheme_id for s in res_over.ineligible_schemes]
        self.assertIn("pm_kisan", ineligible_ids)
        
        pm_kisan_inelig = [s for s in res_over.ineligible_schemes if s.scheme_id == "pm_kisan"][0]
        self.assertTrue(any("exceeds" in r.lower() for r in pm_kisan_inelig.reasons))

    def test_missing_fields(self):
        # User is a student, 20yo, category OBC, but income and state are missing
        profile = UserProfile(
            age=20,
            income=None,
            category="OBC",
            state=None,
            occupation="Student",
            gender="Male"
        )
        res = check_eligibility(profile, self.schemes_list)
        
        # Post Matric Scholarship requires income (max_income=250000). Since it's missing, it should be in missing_info_schemes.
        missing_ids = [s.scheme_id for s in res.missing_info_schemes]
        self.assertIn("post_matric", missing_ids)
        
        post_matric_res = [s for s in res.missing_info_schemes if s.scheme_id == "post_matric"][0]
        self.assertEqual(post_matric_res.missing_fields, ["income"])

    def test_not_eligible_category_mismatch(self):
        # Post Matric scholarship is only for OBC, SC, ST. General student should be ineligible.
        profile = UserProfile(
            age=20,
            income=150000.0,
            category="General",
            state="Kerala",
            occupation="Student",
            gender="Female"
        )
        res = check_eligibility(profile, self.schemes_list)
        ineligible_ids = [s.scheme_id for s in res.ineligible_schemes]
        self.assertIn("post_matric", ineligible_ids)
        
        post_matric_res = [s for s in res.ineligible_schemes if s.scheme_id == "post_matric"][0]
        self.assertTrue(any("Category" in r for r in post_matric_res.reasons))

    def test_multiple_eligible_schemes(self):
        # Female student, 19yo, OBC, income 100,000, state Punjab.
        # Eligible for: Post Matric Scholarship, Mahila Samman Savings Certificate.
        profile = UserProfile(
            age=19,
            income=100000.0,
            category="OBC",
            state="Punjab",
            occupation="Student",
            gender="Female"
        )
        res = check_eligibility(profile, self.schemes_list)
        
        eligible_ids = [s.scheme_id for s in res.eligible_schemes]
        self.assertIn("post_matric", eligible_ids)
        self.assertIn("mahila_samman", eligible_ids)
        self.assertNotIn("pm_kisan", eligible_ids) # Student is not Farmer

if __name__ == "__main__":
    unittest.main()
