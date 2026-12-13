"""
generate_docs.py - writes the knowledge base and the evaluation set.

  data/docs/            8 HR / policy documents of a FICTIONAL company
                        (Nimbus Retail Pvt Ltd), in .md, .pdf and .docx
  data/golden_qa.json   44 test questions: 36 answerable (expected fact + source document)
                        and 8 that the documents do NOT answer (the bot must say so)

All policies, numbers and names are invented for this portfolio project.
"""
import json, re, textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "data" / "docs"
DOCS.mkdir(parents=True, exist_ok=True)

D = {}
D["01_Leave_Policy"] = ("md", """# Leave Policy
Nimbus Retail Pvt Ltd (fictional) · Policy HR-04 · Effective 1 April 2025

## 1. Annual (earned) leave
Full-time employees earn 18 days of annual leave per calendar year, credited at 1.5 days per month. Up to 10 unused days can be carried forward to the next year; anything above 10 days lapses on 31 March. Annual leave must be applied for at least 7 days in advance through the HRMS portal, except in emergencies.

## 2. Sick leave
Employees get 12 days of paid sick leave per year. Sick leave does not carry forward. A medical certificate is required when sick leave exceeds 2 consecutive days.

## 3. Casual leave
Employees get 6 days of casual leave per year for personal matters. Casual leave cannot be combined with annual leave and cannot be taken for more than 3 days at a time.

## 4. Maternity and paternity leave
Maternity leave is 26 weeks of paid leave for the first two children and 12 weeks for the third child onwards, in line with the Maternity Benefit Act. Paternity leave is 10 working days of paid leave, to be taken within 3 months of the child's birth or adoption. Adoption leave for mothers is 12 weeks for a child below 3 months of age.

## 5. Bereavement leave
Employees get 5 days of paid bereavement leave on the death of an immediate family member (spouse, child, parent, sibling or parent-in-law).

## 6. Public holidays
The company observes 12 public holidays per year. The holiday list is published by HR every December for the next calendar year. Store staff who work on a public holiday receive a compensatory day off within 30 days.

## 7. Leave encashment
On resignation, unused annual leave up to a maximum of 30 days is encashed at the basic salary rate. Sick and casual leave are not encashable.
""")

D["02_Hybrid_Work_Policy"] = ("pdf", """# Hybrid and Remote Work Policy
Nimbus Retail Pvt Ltd (fictional) · Policy HR-07 · Effective 1 July 2025

## 1. Who is eligible
Corporate office roles are eligible for hybrid work after completing the 90-day probation period. Store, warehouse and customer-service floor roles are not eligible because they need on-site presence.

## 2. Office attendance
Hybrid employees must work from the office at least 3 days per week. Tuesday and Thursday are team anchor days when every hybrid employee is expected in the office. Managers may ask for additional office days during quarter-end closing.

## 3. Fully remote work
Fully remote work is allowed only with written approval from the department head and HR, and is reviewed every 6 months. Employees may work from outside their base city for up to 20 working days per year without approval, but never from outside India because of data-protection and tax rules.

## 4. Equipment and allowance
The company provides a laptop, headset and monitor. Hybrid employees receive an internet allowance of Rs 1,000 per month, paid with salary. Remote employees may claim a one-time home-office setup allowance of up to Rs 8,000 against bills.

## 5. Working hours
Core collaboration hours are 11:00 to 16:00 IST, when employees must be available online. Outside core hours, employees may plan their own schedule as long as they complete 9 hours including a 1-hour break.
""")

D["03_Travel_and_Expense_Policy"] = ("docx", """# Travel and Expense Policy
Nimbus Retail Pvt Ltd (fictional) · Policy FIN-02 · Effective 1 January 2025

## 1. Booking travel
All business travel must be pre-approved by the reporting manager in the travel portal. Flights must be booked at least 14 days in advance where possible; bookings made later need a written reason. Employees up to Senior Manager travel in economy class. Directors and above may travel in business class on flights longer than 4 hours.

## 2. Hotels
Hotel limits per night are Rs 6,000 in metro cities (Mumbai, Delhi, Bengaluru, Hyderabad, Chennai, Kolkata, Pune) and Rs 4,000 in other cities. Employees staying with friends or family instead of a hotel may claim a flat Rs 1,500 per night.

## 3. Daily allowance
The daily allowance for meals and local transport is Rs 1,200 per day in metro cities and Rs 800 per day in other cities. No receipts are needed for the daily allowance.

## 4. Local conveyance
Use of a personal car for business is reimbursed at Rs 12 per km and a two-wheeler at Rs 5 per km. App-based cabs are reimbursed at actuals with the trip receipt.

## 5. Submitting claims
Expense claims must be submitted within 30 days of the trip's end date with receipts for every item above Rs 500. Claims are reimbursed with the next salary cycle after manager and finance approval. Claims submitted after 60 days are rejected. Alcohol, fines, and personal entertainment are never reimbursable.
""")

D["04_Code_of_Conduct"] = ("md", """# Code of Conduct
Nimbus Retail Pvt Ltd (fictional) · Policy LEG-01 · Effective 1 January 2025

## 1. Respect at work
The company has zero tolerance for harassment, discrimination or bullying based on gender, religion, caste, region, disability, age or sexual orientation.

## 2. Prevention of sexual harassment (POSH)
Complaints of sexual harassment are handled by the Internal Committee (IC) as required by the POSH Act, 2013. Complaints can be made to ic@nimbus-retail.example within 3 months of the incident. The Internal Committee completes its inquiry within 90 days.

## 3. Gifts and hospitality
Employees may accept gifts from vendors or business partners worth up to Rs 2,000 per year from any single party. Any gift above this value must be declared to Compliance within 7 days and is usually returned. Cash or cash-equivalent gifts (gift cards, vouchers) must never be accepted.

## 4. Conflict of interest
Employees must declare any outside employment, directorship or business interest to HR before starting it. Relatives may not be placed in a direct reporting line to each other.

## 5. Speak-up (whistleblower) channel
Concerns about fraud, bribery or policy violations can be reported anonymously through the Ethics Hotline at 1800-000-1234 or ethics@nimbus-retail.example. Retaliation against anyone who speaks up in good faith is a dismissible offence.

## 6. Social media
Employees must not share confidential sales figures, store plans or customer data on social media, and must not speak on behalf of the company without approval from Corporate Communications.
""")

D["05_IT_Security_Policy"] = ("pdf", """# IT and Information Security Policy
Nimbus Retail Pvt Ltd (fictional) · Policy IT-03 · Effective 1 March 2025

## 1. Passwords and login
Passwords must have at least 12 characters and are changed every 90 days. Multi-factor authentication (MFA) is mandatory for email, VPN and the HRMS portal. Never share passwords, including with the IT helpdesk.

## 2. Devices
Only company-issued laptops may be used to access company data. Personal phones may access email only through the approved mobile app. Laptops lock automatically after 5 minutes of inactivity.

## 3. Data classification
Data is classified as Public, Internal, Confidential or Restricted. Customer personal data and salary data are Restricted and may never be uploaded to personal cloud storage or public AI tools. Confidential files must be shared only through company OneDrive with named users.

## 4. Reporting incidents
Report a lost laptop, phishing email or suspected data breach to the IT Security team within 1 hour at security@nimbus-retail.example or on extension 4444. Forward suspicious emails using the "Report Phish" button in Outlook.

## 5. Acceptable use of AI tools
Employees may use the company-approved AI assistant for drafting and analysis. Restricted or Confidential data must not be pasted into any external AI tool that is not approved by IT.

## 6. Software installation
Only software from the company's self-service portal may be installed. Other software needs a ticket to IT with manager approval and takes about 3 working days to review.
""")

D["06_Benefits_and_Insurance"] = ("docx", """# Employee Benefits and Insurance
Nimbus Retail Pvt Ltd (fictional) · Benefits Guide 2025

## 1. Health insurance
All employees are covered by group medical insurance of Rs 5 lakh per family per year, covering the employee, spouse and up to two children. Parents or parents-in-law can be added for an extra premium of Rs 9,500 per parent per year, deducted from salary. Pre-existing conditions are covered from day one.

## 2. Term life and accident cover
Every employee has term life insurance of 3 times annual CTC and personal accident insurance of Rs 20 lakh, paid fully by the company.

## 3. Provident fund and gratuity
The company contributes 12% of basic salary to the Employees' Provident Fund. Gratuity is paid as per the Payment of Gratuity Act after 5 years of continuous service.

## 4. Wellness
Employees get a yearly wellness allowance of Rs 6,000 that can be used for gym memberships, sports, or health check-ups. A free annual health check-up is available for employees above 35 years. The Employee Assistance Programme (EAP) offers 6 free confidential counselling sessions per year.

## 5. Learning and development
Employees can claim up to Rs 25,000 per year for job-related courses and certifications after manager approval. Employees who receive more than Rs 50,000 in total learning support must stay with the company for 12 months after completion or repay the amount on a pro-rata basis.

## 6. Employee discount
Employees get a 15% discount on purchases at all Nimbus Retail stores and the website, up to a purchase limit of Rs 50,000 per year.
""")

D["07_Performance_and_Promotion"] = ("md", """# Performance Review and Promotion Policy
Nimbus Retail Pvt Ltd (fictional) · Policy HR-09 · Effective 1 April 2025

## 1. Review cycle
Performance is reviewed twice a year: a mid-year check-in in October and the annual review in April. Goals are set in the HRMS portal by 30 April each year.

## 2. Ratings
Employees are rated on a 5-point scale: 5 Outstanding, 4 Exceeds expectations, 3 Meets expectations, 2 Partly meets expectations, 1 Does not meet expectations. Ratings are calibrated across each department to keep them fair.

## 3. Salary increments
Annual increments are effective from 1 July. Indicative increment ranges are 12-15% for a rating of 5, 8-11% for 4, 5-7% for 3 and 0-3% for 2. A rating of 1 receives no increment.

## 4. Promotions
Employees become eligible for promotion after at least 18 months in their current role and a rating of 4 or 5 in the latest annual review. Promotions are announced once a year with the July increments.

## 5. Performance improvement plan
Employees rated 1, or rated 2 twice in a row, are placed on a 60-day Performance Improvement Plan (PIP) with clear goals and fortnightly check-ins with their manager and HR.

## 6. Bonus
Corporate employees are eligible for an annual performance bonus of up to 10% of fixed CTC, linked to company results and individual rating, paid in June.
""")

D["08_Onboarding_and_Exit_FAQ"] = ("pdf", """# Onboarding and Exit FAQ
Nimbus Retail Pvt Ltd (fictional) · HR Operations · 2025

## 1. Probation
New employees are on probation for 90 days. During probation the notice period is 15 days on either side. Probation is confirmed by the manager in the HRMS portal.

## 2. First week
On day one, new joiners collect their laptop and ID card from the IT desk on the 3rd floor and complete induction. Payroll and bank details must be submitted within 7 days of joining to be included in that month's salary.

## 3. Salary payment
Salary is paid on the last working day of each month. Payslips are available in the HRMS portal by the 3rd of the next month.

## 4. Notice period
After confirmation, the notice period is 60 days for employees up to Manager level and 90 days for Senior Manager and above. Notice can be bought out by paying basic salary for the remaining days, with manager approval.

## 5. Full and final settlement
The full and final settlement is processed within 45 days of the last working day, after all company assets are returned and exit clearances are complete. The experience letter is issued along with the settlement.

## 6. Referral bonus
Employees who refer a candidate who is hired receive a referral bonus of Rs 25,000 for corporate roles and Rs 5,000 for store roles, paid after the new hire completes 90 days.
""")

# ------------------------------------------------------------------ writers
def to_md(text, path):
    path.write_text(text)

def to_pdf(text, path):
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    cv = canvas.Canvas(str(path), pagesize=A4); w, h = A4; y = h - 55
    for raw in text.strip().split("\n"):
        if raw.startswith("# "):
            font, size, line = "Helvetica-Bold", 15, raw[2:]
        elif raw.startswith("## "):
            font, size, line = "Helvetica-Bold", 12, raw[3:]
        else:
            font, size, line = "Helvetica", 10, raw
        for part in (textwrap.wrap(line, 100) or [""]):
            cv.setFont(font, size); cv.drawString(50, y, part); y -= size + 5
            if y < 60:
                cv.showPage(); y = h - 55
        if raw.startswith("## "):
            y -= 2
    cv.save()

def to_docx(text, path):
    import docx
    d = docx.Document()
    for raw in text.strip().split("\n"):
        if raw.startswith("# "):
            d.add_heading(raw[2:], level=1)
        elif raw.startswith("## "):
            d.add_heading(raw[3:], level=2)
        elif raw.strip():
            d.add_paragraph(raw)
    d.save(path)

for f in DOCS.glob("*"):
    f.unlink()
for name, (fmt, text) in D.items():
    {"md": to_md, "pdf": to_pdf, "docx": to_docx}[fmt](text, DOCS / f"{name}.{fmt}")

# ------------------------------------------------------------------ golden Q&A
G = [  # (question, expected fact (lower-case substrings that must appear), source doc)
    ("How many days of annual leave do I get in a year?", ["18"], "01_Leave_Policy"),
    ("How many unused annual leave days can I carry forward?", ["10"], "01_Leave_Policy"),
    ("When do I need a medical certificate for sick leave?", ["2"], "01_Leave_Policy"),
    ("How long is maternity leave for the first child?", ["26 weeks"], "01_Leave_Policy"),
    ("How many days of paternity leave do fathers get?", ["10"], "01_Leave_Policy"),
    ("Can I take casual leave for a full week?", ["3"], "01_Leave_Policy"),
    ("How much leave is encashed when I resign?", ["30"], "01_Leave_Policy"),
    ("How many days of bereavement leave are allowed?", ["5"], "01_Leave_Policy"),
    ("How many days a week must hybrid employees come to the office?", ["3"], "02_Hybrid_Work_Policy"),
    ("Which days are team anchor days?", ["tuesday", "thursday"], "02_Hybrid_Work_Policy"),
    ("Can store staff work from home?", ["not eligible"], "02_Hybrid_Work_Policy"),
    ("What is the monthly internet allowance for hybrid workers?", ["1,000"], "02_Hybrid_Work_Policy"),
    ("Can I work from Dubai for two weeks?", ["india"], "02_Hybrid_Work_Policy"),
    ("What are the core collaboration hours?", ["11:00", "16:00"], "02_Hybrid_Work_Policy"),
    ("What is the hotel limit per night in Hyderabad?", ["6,000"], "03_Travel_and_Expense_Policy"),
    ("What daily allowance do I get when travelling to a non-metro city?", ["800"], "03_Travel_and_Expense_Policy"),
    ("How much is reimbursed per km for using my own car?", ["12"], "03_Travel_and_Expense_Policy"),
    ("What is the deadline to submit an expense claim?", ["30 days"], "03_Travel_and_Expense_Policy"),
    ("Can a Senior Manager fly business class?", ["economy"], "03_Travel_and_Expense_Policy"),
    ("What can I claim if I stay with family instead of a hotel?", ["1,500"], "03_Travel_and_Expense_Policy"),
    ("What is the maximum value of gifts I can accept from a vendor?", ["2,000"], "04_Code_of_Conduct"),
    ("Can I accept a gift voucher from a supplier?", ["never"], "04_Code_of_Conduct"),
    ("How do I report fraud anonymously?", ["ethics hotline"], "04_Code_of_Conduct"),
    ("Within how many days does the Internal Committee finish a POSH inquiry?", ["90"], "04_Code_of_Conduct"),
    ("What is the minimum password length?", ["12"], "05_IT_Security_Policy"),
    ("How quickly must I report a lost laptop?", ["1 hour"], "05_IT_Security_Policy"),
    ("Can I paste customer data into ChatGPT?", ["restricted"], "05_IT_Security_Policy"),
    ("How long does it take to approve new software?", ["3 working days"], "05_IT_Security_Policy"),
    ("What is the health insurance cover amount?", ["5 lakh"], "06_Benefits_and_Insurance"),
    ("How much does it cost to add my parents to health insurance?", ["9,500"], "06_Benefits_and_Insurance"),
    ("How much can I claim for courses and certifications each year?", ["25,000"], "06_Benefits_and_Insurance"),
    ("How many free counselling sessions does the EAP give?", ["6"], "06_Benefits_and_Insurance"),
    ("What increment do I get with a rating of 4?", ["8-11%"], "07_Performance_and_Promotion"),
    ("When am I eligible for promotion?", ["18 months"], "07_Performance_and_Promotion"),
    ("What is the notice period for a Manager after confirmation?", ["60 days"], "08_Onboarding_and_Exit_FAQ"),
    ("How much is the referral bonus for a corporate role?", ["25,000"], "08_Onboarding_and_Exit_FAQ"),
]
UNANSWERABLE = [
    "What is the company's stock price today?",
    "How many sabbatical months can I take?",
    "What is the dress code on Fridays?",
    "Does the company offer free lunch in the cafeteria?",
    "Who is the CEO of Nimbus Retail?",
    "What is the policy on pets in the office?",
    "How do I apply for an internal job transfer to another country?",
    "What is the bonus for store managers in Diwali season?",
]
golden = [{"id": f"Q{i:02d}", "question": q, "expected": e, "source": s, "answerable": True} for i, (q, e, s) in enumerate(G, 1)]
golden += [{"id": f"U{i:02d}", "question": q, "expected": [], "source": None, "answerable": False} for i, q in enumerate(UNANSWERABLE, 1)]
json.dump(golden, open(ROOT / "data" / "golden_qa.json", "w"), indent=1)
print(f"{len(D)} documents -> {DOCS}\n{len(golden)} golden questions ({len(G)} answerable, {len(UNANSWERABLE)} not answerable)")
