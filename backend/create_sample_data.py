"""
Sample data generator for SchoolGPT testing.

Uses fpdf2 (pure Python) instead of PyMuPDF to create PDF files.
Run this once to create test data files in the data/ directories.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from config import TEXTBOOKS_DIR, SCHOOL_DATA_DIR

import pandas as pd
from fpdf import FPDF


# ─── PDF Helper ───────────────────────────────────────────────────────────────

class SchoolPDF(FPDF):
    """Simple PDF with a header."""
    def header(self):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(40, 80, 160)
        self.cell(0, 10, "SchoolGPT - Sample Textbook", align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_text_color(0, 0, 0)
        self.ln(2)


def add_chapter_page(pdf: FPDF, title: str, content: str):
    """Adds a new page with a title and body content."""
    pdf.add_page()
    # Chapter title
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(20, 60, 140)
    pdf.multi_cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)
    # Body text
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, content)


def create_sample_textbook_pdf():
    """Creates a sample CBSE Science chapter PDF for testing."""
    pdf_path = TEXTBOOKS_DIR / "Science_Class10_Sample.pdf"
    if pdf_path.exists():
        print(f"  → {pdf_path.name} already exists, skipping")
        return

    pdf = SchoolPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Page 1 - Life Processes
    add_chapter_page(pdf, "Chapter 6: LIFE PROCESSES", """
Living organisms carry out various processes to sustain life.
These processes include nutrition, respiration, transportation,
and excretion. All these processes together are called life processes.

NUTRITION
Nutrition is the process of taking in food and using it for growth,
metabolism, and repair. Organisms can be classified as autotrophs
(make their own food) or heterotrophs (depend on others for food).

PHOTOSYNTHESIS
Photosynthesis is the process by which green plants manufacture food
using sunlight, water, and carbon dioxide.

Chemical equation:
6CO2 + 6H2O + sunlight -> C6H12O6 + 6O2

This process occurs in the chloroplasts of plant cells.
Chloroplasts contain a green pigment called chlorophyll,
which absorbs light energy.

Conditions required for photosynthesis:
1. Sunlight (energy source)
2. Water (absorbed by roots)
3. Carbon dioxide (from air through stomata)
4. Chlorophyll (the green pigment)
""".strip())

    # Page 2 - Respiration
    add_chapter_page(pdf, "Chapter 6 (continued): RESPIRATION", """
RESPIRATION
Respiration is the process of releasing energy from food.
It occurs in two types:

1. AEROBIC RESPIRATION (with oxygen):
   C6H12O6 + 6O2 -> 6CO2 + 6H2O + Energy (36-38 ATP)
   This occurs in the mitochondria.
   It produces more energy than anaerobic respiration.

2. ANAEROBIC RESPIRATION (without oxygen):
   In yeast: C6H12O6 -> 2C2H5OH + 2CO2 + Energy (2 ATP)
   In muscles: C6H12O6 -> 2C3H6O3 + Energy
   Lactic acid causes muscle cramps during exercise.

TRANSPORTATION IN PLANTS
Plants have two main transport systems:
- Xylem: transports water and minerals upward from roots to leaves
- Phloem: transports food (sucrose) from leaves to all parts

HUMAN CIRCULATORY SYSTEM
The heart pumps blood through the body.
Blood contains red blood cells (carry oxygen via hemoglobin),
white blood cells (fight infection), platelets (clotting),
and plasma (liquid component).

Blood pressure: systolic/diastolic (normal: 120/80 mmHg)
""".strip())

    # Page 3 - Control and Coordination
    add_chapter_page(pdf, "Chapter 7: CONTROL AND COORDINATION", """
NERVOUS SYSTEM
The nervous system coordinates body activities.
It consists of:
- Central Nervous System (CNS): Brain and spinal cord
- Peripheral Nervous System (PNS): All other nerves

NEURONS
A neuron (nerve cell) is the basic unit of the nervous system.
Parts of a neuron:
1. Cell body (soma): contains the nucleus
2. Dendrites: receive signals from other neurons
3. Axon: carries signals away from cell body
4. Synaptic terminals: pass signals to next neuron

REFLEX ACTION
A reflex action is an automatic, rapid response to a stimulus.
It does not involve the brain.
Example: withdrawing hand from a hot object.
Reflex arc: Receptor -> Sensory nerve -> Spinal cord -> Motor nerve -> Effector

ENDOCRINE SYSTEM
Hormones are chemical messengers secreted by endocrine glands.
Key hormones:
- Insulin (pancreas): regulates blood sugar
- Adrenaline (adrenal gland): fight or flight response
- Thyroxine (thyroid): controls metabolism
- Growth hormone (pituitary): regulates growth
""".strip())

    pdf.output(str(pdf_path))
    print(f"  OK Created: {pdf_path.name}")


def create_sample_marks_excel():
    """Creates a sample student marks Excel file."""
    excel_path = SCHOOL_DATA_DIR / "Student_Marks_Class10A.xlsx"
    if excel_path.exists():
        print(f"  -> {excel_path.name} already exists, skipping")
        return

    import random
    random.seed(42)

    students = [
        "Arjun Kumar", "Priya Sharma", "Mohammed Ali", "Divya Nair",
        "Rahul Verma", "Sneha Patel", "Karthik Raj", "Ananya Singh",
        "Vijay Rajan", "Lakshmi Devi", "Sanjay Gupta", "Pooja Mehta",
        "Arun Babu", "Kavitha Suresh", "Deepak Nair", "Meena Pillai",
        "Suresh Kumar", "Rekha Thomas", "Bala Krishnan", "Sunita Iyer",
        "Ravi Shankar", "Uma Devi", "Ganesh Murugan", "Nithya Raj",
        "Harish Babu", "Saranya Suresh", "Manoj Kumar", "Lavanya Nair",
        "Vinod Kumar", "Padma Lakshmi", "Rajesh Rajan", "Geetha Menon"
    ]

    data = []
    for i, name in enumerate(students):
        tamil   = random.randint(72, 100)
        english = random.randint(68, 99)
        maths   = random.randint(75, 100)
        science = random.randint(70, 100)
        social  = random.randint(65, 98)
        total   = tamil + english + maths + science + social
        percentage = round(total / 5, 1)

        if percentage >= 90:   grade = "A+"
        elif percentage >= 80: grade = "A"
        elif percentage >= 70: grade = "B+"
        elif percentage >= 60: grade = "B"
        else:                  grade = "C"

        data.append({
            "Roll No": i + 1,
            "Name": name,
            "Class": "10",
            "Section": "A",
            "Tamil": tamil,
            "English": english,
            "Maths": maths,
            "Science": science,
            "Social Science": social,
            "Total": total,
            "Percentage": percentage,
            "Grade": grade
        })

    df = pd.DataFrame(data)
    df.to_excel(str(excel_path), index=False)
    print(f"  OK Created: {excel_path.name}")
    print(f"     {len(df)} students | Avg total: {df['Total'].mean():.1f}")
    print(f"     Above 480: {(df['Total'] >= 480).sum()} students")


def create_fee_structure_csv():
    """Creates a sample fee structure CSV."""
    csv_path = SCHOOL_DATA_DIR / "Fee_Structure_2024-25.csv"
    if csv_path.exists():
        print(f"  -> {csv_path.name} already exists, skipping")
        return

    data = [
        {"Category": "Tuition Fee",                  "Class 1-5": 12000, "Class 6-8": 15000, "Class 9-10": 18000, "Class 11-12": 22000, "Frequency": "Annual"},
        {"Category": "Development Fee",               "Class 1-5": 3000,  "Class 6-8": 3000,  "Class 9-10": 4000,  "Class 11-12": 4000,  "Frequency": "Annual"},
        {"Category": "Lab Fee",                       "Class 1-5": 0,     "Class 6-8": 1500,  "Class 9-10": 2500,  "Class 11-12": 3000,  "Frequency": "Annual"},
        {"Category": "Sports Fee",                    "Class 1-5": 1000,  "Class 6-8": 1200,  "Class 9-10": 1500,  "Class 11-12": 1500,  "Frequency": "Annual"},
        {"Category": "Library Fee",                   "Class 1-5": 500,   "Class 6-8": 500,   "Class 9-10": 800,   "Class 11-12": 800,   "Frequency": "Annual"},
        {"Category": "Computer Fee",                  "Class 1-5": 1000,  "Class 6-8": 1200,  "Class 9-10": 1500,  "Class 11-12": 1500,  "Frequency": "Annual"},
        {"Category": "Exam Fee",                      "Class 1-5": 500,   "Class 6-8": 600,   "Class 9-10": 800,   "Class 11-12": 1000,  "Frequency": "Per Term"},
        {"Category": "School Bus Fee (10km radius)",  "Class 1-5": 8000,  "Class 6-8": 8000,  "Class 9-10": 8000,  "Class 11-12": 8000,  "Frequency": "Annual"},
        {"Category": "School Bus Fee (beyond 10km)", "Class 1-5": 12000, "Class 6-8": 12000, "Class 9-10": 12000, "Class 11-12": 12000, "Frequency": "Annual"},
    ]

    pd.DataFrame(data).to_csv(str(csv_path), index=False)
    print(f"  OK Created: {csv_path.name}")


def create_staff_csv():
    """Creates a sample staff information CSV."""
    csv_path = SCHOOL_DATA_DIR / "Staff_Directory_2024-25.csv"
    if csv_path.exists():
        print(f"  -> {csv_path.name} already exists, skipping")
        return

    data = [
        {"Name": "Dr. Meenakshi Sundaram", "Designation": "Principal",       "Department": "Administration",    "Qualification": "PhD Education",           "Experience (Years)": 25},
        {"Name": "Mr. Ramesh Babu",        "Designation": "Vice Principal",  "Department": "Administration",    "Qualification": "M.Ed",                    "Experience (Years)": 18},
        {"Name": "Mrs. Kavitha Rajan",     "Designation": "Senior Teacher",  "Department": "Mathematics",       "Qualification": "M.Sc Mathematics, B.Ed",  "Experience (Years)": 15},
        {"Name": "Mr. Suresh Nair",        "Designation": "Senior Teacher",  "Department": "Science",           "Qualification": "M.Sc Physics, B.Ed",      "Experience (Years)": 12},
        {"Name": "Mrs. Lakshmi Priya",     "Designation": "Teacher",         "Department": "English",           "Qualification": "MA English, B.Ed",        "Experience (Years)": 8},
        {"Name": "Mr. Anand Kumar",        "Designation": "Teacher",         "Department": "Social Science",    "Qualification": "MA History, B.Ed",        "Experience (Years)": 10},
        {"Name": "Mrs. Geetha Krishnan",   "Designation": "Teacher",         "Department": "Tamil",             "Qualification": "MA Tamil, B.Ed",          "Experience (Years)": 14},
        {"Name": "Mr. Vijay Raj",          "Designation": "Sports Coach",    "Department": "Physical Education","Qualification": "B.P.Ed, NIS Certified",   "Experience (Years)": 7},
        {"Name": "Mrs. Priya Menon",       "Designation": "Librarian",       "Department": "Library",           "Qualification": "B.Lib",                   "Experience (Years)": 9},
        {"Name": "Mr. Balu Murugan",       "Designation": "Computer Teacher","Department": "Computer Science",  "Qualification": "MCA, B.Ed",               "Experience (Years)": 6},
    ]

    pd.DataFrame(data).to_csv(str(csv_path), index=False)
    print(f"  OK Created: {csv_path.name} (10 staff members)")


def create_sports_pdf():
    """Creates a sample sports and achievements PDF using fpdf2."""
    pdf_path = SCHOOL_DATA_DIR / "Sports_and_Achievements_2024.pdf"
    if pdf_path.exists():
        print(f"  -> {pdf_path.name} already exists, skipping")
        return

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(20, 100, 60)
    pdf.cell(0, 10, "SPORTS & CO-CURRICULAR ACHIEVEMENTS 2023-24", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 7, """
SPORTS DEPARTMENT OVERVIEW
Our school has a dedicated sports department with 3 certified coaches and state-of-the-art facilities including a cricket ground, basketball court, volleyball court, and a 400m running track.

ACHIEVEMENTS 2023-24:
District Level:
- Cricket team: District Champions (U-17)
- Kabaddi team: Runner-up (U-14 Girls)
- Athletics: 4 students qualified for State level (100m, 200m, Long Jump, Shot Put)
- Chess: 2 students won district championship

State Level:
- Arjun Kumar (Class 10-A): Bronze medal in 100m sprint
- Priya Sharma (Class 10-A): Silver medal in Long Jump

National Level Qualifiers:
- 1 student qualified for National Sub-Junior Cricket tournament

TRAINING PROGRAMS:
- Morning practice: 5:30 AM to 7:00 AM (all sports)
- Evening sessions: 4:00 PM to 6:00 PM
- Summer sports camp: 45 days during vacation
- Annual sports day held on January 26th every year

FACILITIES:
- Cricket ground with turf wicket
- Basketball court (2 courts)
- Volleyball court (indoor and outdoor)
- Badminton court (4 indoor courts)
- Table tennis room (6 tables)
- Gym with modern equipment (for Classes 9-12)
- Swimming pool (25m, 4 lanes) - under construction, opening 2025

SPORTS FEE: Rs. 1,500/- per year (included in overall fee structure)
""".strip())

    pdf.output(str(pdf_path))
    print(f"  OK Created: {pdf_path.name}")


if __name__ == "__main__":
    print("Creating sample data for SchoolGPT...\n")

    print("Creating sample textbook PDF...")
    create_sample_textbook_pdf()

    print("\nCreating student marks Excel...")
    create_sample_marks_excel()

    print("\nCreating fee structure CSV...")
    create_fee_structure_csv()

    print("\nCreating staff directory CSV...")
    create_staff_csv()

    print("\nCreating sports achievements PDF...")
    create_sports_pdf()

    print("\nAll sample data created!")
    print(f"   Textbooks  : {TEXTBOOKS_DIR}")
    print(f"   School data: {SCHOOL_DATA_DIR}")
