"""Sample college notices for Demo Mode.

The organisation and companies are fictional. Dates are generated relative to the day the demo is
loaded so the dashboard always shows a realistic mix of upcoming, urgent and overdue deadlines.
The structured analyses below are hand-written sample data (source='demo'), NOT live AI output.
"""
from datetime import date, datetime, timedelta

from . import db

COLLEGE = "NORTHFIELD INSTITUTE OF TECHNOLOGY"


def _build(today: date) -> list[dict]:
    d = lambda n: (today + timedelta(days=n)).isoformat()  # noqa: E731
    f = lambda n: (today + timedelta(days=n)).strftime("%d %B %Y")  # noqa: E731

    return [
        dict(
            ago=0, done=1,
            text=f"""{COLLEGE}
Training & Placement Cell
Ref: NIT/TPC/2026/142                                   Date: {f(-1)}

Subject: Campus Recruitment Drive – Zentrix Technologies (Graduate Engineer Trainee)

Zentrix Technologies will conduct an on-campus recruitment drive for the role of Graduate Engineer Trainee.
CTC: 7.2 LPA. Job location: Bengaluru / Pune.

Eligibility: B.Tech (CSE, IT, ECE) final year students of the 2027 batch with minimum 7.0 CGPA and no active backlogs.

All interested students must register on the placement portal on or before {f(3)} (5:00 PM). Late registrations will not be entertained.
The drive will be held on {f(8)} at 9:00 AM.
Venue: Main Auditorium, Block A.

Documents required: Updated resume (PDF), College ID card, two passport-size photographs, mark sheets of all semesters.
Students must report in formal attire 30 minutes before the pre-placement talk. Mobile phones are not allowed during the aptitude test.

Dr. R. Menon, Training & Placement Officer""",
            a=dict(title="Zentrix Technologies Campus Drive – Graduate Engineer Trainee", category="Placement",
                   summary="Zentrix Technologies is hiring Graduate Engineer Trainees (7.2 LPA) from the 2027 batch. Eligible students must register on the placement portal by the deadline and attend the drive in the Main Auditorium.",
                   important_dates=[{"label": "Registration closes (5:00 PM)", "date": d(3)}, {"label": "Recruitment drive", "date": d(8)}],
                   deadline=d(3), eligibility=["B.Tech CSE, IT, ECE – 2027 batch", "Minimum 7.0 CGPA", "No active backlogs"],
                   required_documents=["Updated resume (PDF)", "College ID card", "Two passport-size photographs", "Mark sheets of all semesters"],
                   venue="Main Auditorium, Block A",
                   instructions=["Late registrations will not be entertained", "Report in formal attire 30 minutes before the pre-placement talk", "Mobile phones not allowed during the aptitude test"],
                   action_items=["Register on the placement portal", "Update resume and export as PDF", "Collect mark sheets and two photographs", "Attend the drive in formal attire"],
                   priority="High")),
        dict(
            ago=1, done=0,
            text=f"""{COLLEGE}
Office of the Controller of Examinations

NOTICE: End Semester Examination Form Submission – Odd Semester

All students are informed that the End Semester Examination forms must be submitted online through the ERP portal latest by {f(2)}.
A late fee of Rs. 500 will be charged for submissions after the due date, and no forms will be accepted after {f(5)}.

The End Semester Examinations will commence from {f(20)}. Admit cards will be available on the ERP portal from {f(15)}.

Students with attendance below 75% will not be permitted to appear in the examination.
Fee for examination: Rs. 1,200 per semester (payable online).

Controller of Examinations""",
            a=dict(title="End Semester Examination Form Submission", category="Examination",
                   summary="Exam forms for the odd-semester end-sem exams must be submitted on the ERP portal with a Rs. 1,200 fee. A Rs. 500 late fee applies after the due date and forms close completely three days later.",
                   important_dates=[{"label": "Exam form due", "date": d(2)}, {"label": "Last date with late fee", "date": d(5)},
                                    {"label": "Admit cards available", "date": d(15)}, {"label": "Exams begin", "date": d(20)}],
                   deadline=d(2), eligibility=["Students with at least 75% attendance"], required_documents=[], venue="ERP portal (online)",
                   instructions=["Late fee of Rs. 500 after the due date", "Students below 75% attendance will be debarred", "Exam fee Rs. 1,200 payable online"],
                   action_items=["Submit exam form on ERP portal", "Pay Rs. 1,200 examination fee online", "Download admit card when released"],
                   priority="High")),
        dict(
            ago=2, done=0,
            text=f"""{COLLEGE}
Scholarship Section

Subject: Merit-cum-Means Scholarship 2026-27 – Applications Open

Applications are invited for the Institute Merit-cum-Means Scholarship for the academic year 2026-27.
Scholarship amount: Rs. 50,000 per annum (tuition fee waiver).

Eligibility criteria:
- Annual family income below Rs. 4,50,000
- Minimum 8.0 CGPA in the previous academic year
- Not receiving any other scholarship

Documents required: Income certificate issued by Tehsildar, previous semester mark sheet, Aadhaar card, bank passbook copy, fee receipt.

Eligible students should fill the online form and submit hard copies of documents at the Scholarship Section (Room 104, Admin Block) on or before {f(6)}.
Incomplete applications will be rejected.

Dean, Student Welfare""",
            a=dict(title="Merit-cum-Means Scholarship 2026-27", category="Scholarship",
                   summary="The institute offers a Rs. 50,000/year tuition waiver to students with family income under Rs. 4.5 lakh and CGPA of 8.0 or above. Apply online and submit document copies at Room 104, Admin Block.",
                   important_dates=[{"label": "Application & documents due", "date": d(6)}], deadline=d(6),
                   eligibility=["Annual family income below Rs. 4,50,000", "Minimum 8.0 CGPA in previous year", "Not receiving any other scholarship"],
                   required_documents=["Income certificate (Tehsildar)", "Previous semester mark sheet", "Aadhaar card", "Bank passbook copy", "Fee receipt"],
                   venue="Scholarship Section, Room 104, Admin Block",
                   instructions=["Incomplete applications will be rejected"],
                   action_items=["Get income certificate from Tehsildar", "Fill the online scholarship form", "Submit document hard copies at Room 104"],
                   priority="High")),
        dict(
            ago=3, done=0,
            text=f"""{COLLEGE}
Accounts Department

FEE NOTICE – Even Semester (January–May 2027)

All students are hereby informed that the tuition fee for the even semester must be paid on or before {f(9)}.
Tuition fee: Rs. 72,500. Hostel fee (for hostellers): Rs. 38,000.

A late fine of Rs. 100 per day will be levied after the due date. Students who fail to pay the fee by {f(24)} will have their semester registration cancelled.

Payment modes: Online via ERP portal (net banking / UPI) or demand draft in favour of "Northfield Institute of Technology".
Students availing education loans must submit the bank sanction letter at the Accounts Office.

Finance Officer""",
            a=dict(title="Even Semester Fee Payment", category="Fees",
                   summary="Even-semester tuition (Rs. 72,500) and hostel fees (Rs. 38,000) are due soon. A Rs. 100/day fine applies after the due date, and registration is cancelled if unpaid by the final cut-off.",
                   important_dates=[{"label": "Fee due date", "date": d(9)}, {"label": "Registration cancelled if unpaid", "date": d(24)}],
                   deadline=d(9), eligibility=["All students"], required_documents=["Bank sanction letter (education-loan students only)"], venue="Accounts Office / ERP portal",
                   instructions=["Late fine of Rs. 100 per day after due date", "Pay online via ERP or by demand draft"],
                   action_items=["Pay tuition fee on ERP portal", "Pay hostel fee if applicable", "Submit loan sanction letter if using education loan"],
                   priority="Medium")),
        dict(
            ago=4, done=0,
            text=f"""{COLLEGE}
Innovation & Entrepreneurship Cell

CODESPRINT 2027 – 36-Hour National Hackathon

The E-Cell is proud to announce CodeSprint 2027, a 36-hour hackathon with prizes worth Rs. 3,00,000.
Themes: HealthTech, FinTech, Sustainability, Open Innovation.

Team size: 2 to 4 members. Open to students of all branches and years.
Registration deadline: {f(14)}. Shortlisted teams will be announced on {f(18)}.
Hackathon dates: {f(28)} to {f(29)}.
Venue: Innovation Centre, 3rd Floor, Block C.

Teams must submit a one-page idea abstract during registration. Participants should bring their own laptops and chargers.
Food and accommodation will be provided.

Convener, E-Cell""",
            a=dict(title="CodeSprint 2027 – 36-Hour Hackathon", category="Event",
                   summary="A 36-hour national hackathon with Rs. 3 lakh in prizes, open to teams of 2–4 from any branch. Register with a one-page idea abstract before the deadline.",
                   important_dates=[{"label": "Registration deadline", "date": d(14)}, {"label": "Shortlist announced", "date": d(18)},
                                    {"label": "Hackathon begins", "date": d(28)}, {"label": "Hackathon ends", "date": d(29)}],
                   deadline=d(14), eligibility=["Students of all branches and years", "Teams of 2 to 4 members"],
                   required_documents=["One-page idea abstract"], venue="Innovation Centre, 3rd Floor, Block C",
                   instructions=["Bring your own laptop and charger", "Food and accommodation provided"],
                   action_items=["Form a team of 2–4 members", "Write one-page idea abstract", "Register team before the deadline"],
                   priority="Medium")),
        dict(
            ago=5, done=0,
            text=f"""{COLLEGE}
Office of Research & Development

Summer Research Internship Programme (SRIP) 2027

Applications are invited from pre-final year B.Tech students for an 8-week summer research internship in the institute's research labs (AI, Robotics, Renewable Energy, VLSI).
Stipend: Rs. 10,000 per month.

Eligibility: Pre-final year students with CGPA 7.5 and above.
Applications must be submitted through the R&D portal by {f(12)}.
Required: Statement of purpose (500 words), resume, one letter of recommendation from a faculty member.

Interviews for shortlisted candidates: {f(19)} (online).
Internship period: May–June 2027.

Dean, R&D""",
            a=dict(title="Summer Research Internship Programme (SRIP) 2027", category="Internship",
                   summary="An 8-week paid research internship (Rs. 10,000/month) in the institute's AI, Robotics, Renewable Energy and VLSI labs for pre-final-year students with CGPA 7.5+.",
                   important_dates=[{"label": "Application deadline", "date": d(12)}, {"label": "Online interviews", "date": d(19)}],
                   deadline=d(12), eligibility=["Pre-final year B.Tech students", "CGPA 7.5 and above"],
                   required_documents=["Statement of purpose (500 words)", "Resume", "Faculty letter of recommendation"], venue="R&D portal (online)",
                   instructions=["Internship runs May–June 2027"],
                   action_items=["Write 500-word statement of purpose", "Request a recommendation letter from faculty", "Apply on the R&D portal"],
                   priority="Medium")),
        dict(
            ago=6, done=1,
            text=f"""{COLLEGE}
Department of Computer Science & Engineering

Workshop on Generative AI and Large Language Models

The Department of CSE is organising a hands-on workshop on Generative AI and LLM application development.
Date: {f(1)}, 10:00 AM to 4:00 PM.
Venue: Seminar Hall 2, CSE Block.
Resource person: Industry expert from Nimbus Analytics.

Open to 2nd and 3rd year students. Limited to 120 seats on a first-come, first-served basis.
Register via the Google Form shared on the department notice board. Participation certificates will be provided.
Participants must bring laptops with Python 3.10+ installed.

HoD, CSE""",
            a=dict(title="Workshop on Generative AI and Large Language Models", category="Workshop",
                   summary="A full-day hands-on GenAI/LLM workshop for 2nd and 3rd year students in Seminar Hall 2, limited to 120 seats with certificates provided.",
                   important_dates=[{"label": "Workshop (10 AM – 4 PM)", "date": d(1)}], deadline=d(1),
                   eligibility=["2nd and 3rd year students", "120 seats, first-come first-served"], required_documents=[],
                   venue="Seminar Hall 2, CSE Block",
                   instructions=["Bring a laptop with Python 3.10+ installed", "Participation certificates will be provided"],
                   action_items=["Register via the department Google Form", "Install Python 3.10+ on laptop"],
                   priority="Low")),
        dict(
            ago=7, done=0,
            text=f"""{COLLEGE}
Office of the Dean (Academics)

NOTICE: Attendance Shortage – Mid-Semester Review

As per the mid-semester attendance review, students listed in the annexure have attendance below 75% in one or more courses.
Such students must meet their respective class advisors and submit a written explanation along with supporting documents (medical certificates, if any) on or before {f(4)}.

Students failing to regularise their attendance will be debarred from the end semester examinations.
Parents of the concerned students will also be informed.

Dean (Academics)""",
            a=dict(title="Attendance Shortage – Mid-Semester Review", category="Academic",
                   summary="Students below 75% attendance must meet their class advisor and submit an explanation with supporting documents, or they will be debarred from end-semester exams.",
                   important_dates=[{"label": "Submit explanation", "date": d(4)}], deadline=d(4),
                   eligibility=["Students listed in the annexure (attendance below 75%)"],
                   required_documents=["Written explanation", "Medical certificates (if any)"], venue="Class advisor's office",
                   instructions=["Failure to regularise leads to debarment from end-sem exams", "Parents will be informed"],
                   action_items=["Check whether your name is in the annexure", "Meet your class advisor", "Submit explanation with medical certificate"],
                   priority="High")),
        dict(
            ago=8, done=0,
            text=f"""{COLLEGE}
Cultural Committee

AURORA 2027 – Annual Cultural Fest: Call for Volunteers

AURORA 2027 will be held from {f(35)} to {f(37)}. The Cultural Committee invites student volunteers for hospitality, stage management, publicity and logistics teams.

Interested students can sign up at the Student Activity Centre or via the fest website before {f(18)}.
An orientation meeting for selected volunteers will be held on {f(22)} at 5:00 PM in the Open Air Theatre.
Volunteers will receive certificates and fest merchandise.

Student Secretary, Cultural Committee""",
            a=dict(title="AURORA 2027 Cultural Fest – Call for Volunteers", category="Event",
                   summary="The annual cultural fest is recruiting volunteers for hospitality, stage, publicity and logistics. Sign up at the Student Activity Centre or the fest website.",
                   important_dates=[{"label": "Volunteer sign-up closes", "date": d(18)}, {"label": "Volunteer orientation (5 PM)", "date": d(22)},
                                    {"label": "Fest begins", "date": d(35)}, {"label": "Fest ends", "date": d(37)}],
                   deadline=d(18), eligibility=["All students"], required_documents=[], venue="Student Activity Centre / Open Air Theatre",
                   instructions=["Volunteers receive certificates and merchandise"],
                   action_items=["Sign up as a volunteer", "Attend volunteer orientation"],
                   priority="Low")),
        dict(
            ago=9, done=0,
            text=f"""{COLLEGE}
Training & Placement Cell

Internship Opportunity – Nimbus Analytics (Data Science Intern, 6 months)

Nimbus Analytics is offering 6-month internships for the role of Data Science Intern with a stipend of Rs. 25,000 per month and a possible pre-placement offer.

Eligibility: Final year B.Tech / M.Tech students (all branches) with knowledge of Python, SQL and statistics. Minimum CGPA 6.5.

Apply through the placement portal by {f(5)}. Shortlisted students will take an online assessment on {f(10)}.
Students must obtain a No Objection Certificate (NOC) from their HoD before joining.
Documents: Resume, NOC from HoD, latest mark sheet.

Training & Placement Officer""",
            a=dict(title="Nimbus Analytics – Data Science Intern (6 months)", category="Internship",
                   summary="A 6-month Data Science internship at Rs. 25,000/month with a possible PPO, open to final-year B.Tech/M.Tech students with Python, SQL and statistics skills.",
                   important_dates=[{"label": "Application deadline", "date": d(5)}, {"label": "Online assessment", "date": d(10)}],
                   deadline=d(5), eligibility=["Final year B.Tech / M.Tech, all branches", "Python, SQL and statistics", "Minimum CGPA 6.5"],
                   required_documents=["Resume", "NOC from HoD", "Latest mark sheet"], venue="Placement portal (online)",
                   instructions=["NOC from HoD required before joining"],
                   action_items=["Apply on the placement portal", "Request NOC from HoD", "Prepare for the online assessment"],
                   priority="High")),
        dict(
            ago=10, done=1,
            text=f"""{COLLEGE}
Office of the Controller of Examinations

Supplementary Examination Registration – Backlog Courses

Students with backlog courses who wish to appear in the supplementary examinations must register through the ERP portal by {f(-3)}.
Fee: Rs. 800 per course.
Supplementary examinations will be held from {f(25)}.

Controller of Examinations""",
            a=dict(title="Supplementary Exam Registration – Backlog Courses", category="Examination",
                   summary="Students with backlogs needed to register for supplementary exams on the ERP portal (Rs. 800 per course). The registration window has already closed.",
                   important_dates=[{"label": "Registration closed", "date": d(-3)}, {"label": "Supplementary exams begin", "date": d(25)}],
                   deadline=d(-3), eligibility=["Students with backlog courses"], required_documents=[], venue="ERP portal",
                   instructions=["Fee Rs. 800 per course"],
                   action_items=["Register for backlog courses on ERP", "Pay Rs. 800 per course"],
                   priority="Medium")),
        dict(
            ago=11, done=0,
            text=f"""{COLLEGE}
Hostel Administration

Hostel Room Renewal for Even Semester

All hostel residents who wish to continue in the hostel for the even semester must submit the room renewal form to the Chief Warden's office by {f(16)}.
Students must clear all mess dues before renewal. Rooms of students who do not renew will be allotted to waitlisted applicants.
Documents: Renewal form, mess dues clearance slip, parent consent letter.

Chief Warden""",
            a=dict(title="Hostel Room Renewal – Even Semester", category="Hostel",
                   summary="Hostel residents must submit a renewal form and clear mess dues to keep their room next semester; unrenewed rooms go to waitlisted students.",
                   important_dates=[{"label": "Renewal form due", "date": d(16)}], deadline=d(16),
                   eligibility=["Current hostel residents"], required_documents=["Renewal form", "Mess dues clearance slip", "Parent consent letter"],
                   venue="Chief Warden's office",
                   instructions=["Clear all mess dues before renewal", "Unrenewed rooms will go to waitlisted applicants"],
                   action_items=["Clear pending mess dues", "Get parent consent letter signed", "Submit renewal form to Chief Warden"],
                   priority="Medium")),
    ]


def load_demo(replace: bool = True):
    """Insert the sample notices + auto-generated tasks (source='demo')."""
    if replace:
        db.clear_source("demo")
    today = date.today()
    for n in reversed(_build(today)):
        created = (datetime.now() - timedelta(days=n["ago"], hours=n["ago"] * 2)).isoformat(timespec="seconds")
        nid = db.add_notice(n["a"], "demo", n["text"], filename="sample_notice.pdf", created_at=created)
        if n["done"]:
            for t in db.get_tasks():
                if t["notice_id"] == nid:
                    db.set_task_status(t["id"], True)
                    break


def sample_texts() -> list[tuple[str, str]]:
    """(title, raw_text) pairs used for the 'try a sample notice' feature on the Upload page."""
    return [(n["a"]["title"], n["text"]) for n in _build(date.today())]
