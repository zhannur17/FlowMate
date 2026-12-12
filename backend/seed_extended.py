
from datetime import date, datetime, timedelta

from backend.database import Base, engine, SessionLocal

from backend.models import (
    Employee,
    OnboardingTask,
    TrainingSession,
    EquipmentRequest,
    CompanyPolicy
)


EMPLOYEES = [
    ("Olivia Chen", "olivia", "Product Designer",
     "Product & Design", "London", "Hybrid", 18, 12),

    ("James Miller", "james", "Backend Engineer",
     "Engineering", "Astana", "Remote", 0, 0),

    ("Sarah Parker", "sarah", "Marketing Specialist",
     "Marketing", "Berlin", "Hybrid", 9, 5),

    ("Michael Brown", "michael", "DevOps Engineer",
     "Engineering", "London", "Remote", 7, 6),

    ("Aisha Khan", "aisha", "Data Scientist",
     "Analytics", "Astana", "Hybrid", 4, 3),

    ("Lucas Weber", "lucas", "Financial Analyst",
     "Finance", "Berlin", "Office", 10, 8),

    ("Sophia Lee", "sophia", "HR Coordinator",
     "Human Resources", "London", "Office", 3, 2),

    ("Noah Garcia", "noah", "Frontend Engineer",
     "Engineering", "Astana", "Remote", 6, 4),

    ("Isabella Rossi", "isabella", "Product Manager",
     "Product & Design", "Berlin", "Hybrid", 15, 11),

    ("Ethan Davis", "ethan", "Digital Marketing Manager",
     "Marketing", "London", "Remote", 5, 4),

    ("Amir Hassan", "amir", "Business Intelligence Analyst",
     "Analytics", "Astana", "Office", 8, 7),

    ("Mia Thompson", "mia", "Finance Specialist",
     "Finance", "London", "Hybrid", 2, 1),
]


GENERAL_TASKS = [
    ("Complete employee profile",
     "HR", "High", 0,
     "Verify personal details and emergency contacts."),

    ("Review company policies",
     "HR", "High", 1,
     "Read workplace, leave and equipment policies."),

    ("Complete security training",
     "Training", "High", 3,
     "Complete mandatory information security training."),

    ("Set up work equipment",
     "IT", "Medium", 2,
     "Configure the company workstation and accessories."),

    ("Meet your team",
     "Social", "Medium", 3,
     "Attend an introductory meeting with your team."),

    ("Attend company orientation",
     "Training", "High", 4,
     "Learn about company values and organizational structure."),

    ("Complete first-week review",
     "HR", "Medium", 7,
     "Discuss onboarding progress and challenges with your manager."),

    ("Activate multi-factor authentication",
     "Security", "High", 1,
     "Enable MFA on all mandatory corporate accounts."),

    ("Confirm onboarding checklist",
     "HR", "High", 14,
     "Review outstanding tasks and confirm onboarding completion."),
]


DEPARTMENT_TASKS = {
    "Engineering": [
        "Configure development environment",
        "Review engineering documentation",
        "Meet engineering manager"
    ],

    "Human Resources": [
        "Review recruitment procedures",
        "Learn the HR management system",
        "Meet HR department"
    ],

    "Analytics": [
        "Review data governance policies",
        "Configure analytics tools",
        "Meet analytics team"
    ],

    "Product & Design": [
        "Review product design guidelines",
        "Explore the company design system",
        "Meet product stakeholders"
    ],

    "Marketing": [
        "Review brand and communication guidelines",
        "Explore marketing campaign tools",
        "Meet marketing stakeholders"
    ],

    "Finance": [
        "Review financial reporting procedures",
        "Configure financial management tools",
        "Complete finance compliance introduction"
    ]
}


DEPARTMENT_TRAINING = {
    "Engineering": "Engineering Tools and Development Workflow",
    "Human Resources": "HR Systems and Employee Data",
    "Analytics": "Data Governance and Analytics",
    "Product & Design": "Product Design and Accessibility",
    "Marketing": "Brand Guidelines and Marketing Tools",
    "Finance": "Financial Compliance and Reporting"
}


NEW_POLICIES = [
    # HUMAN RESOURCES

    (
        "Probation Period Policy",
        "HR",
        "The standard probation period is 90 calendar days. "
        "Managers conduct progress reviews after 30, 60 and 90 days. "
        "Employees should discuss performance expectations during "
        "their first week. Probation does not remove eligibility "
        "for standard employee benefits."
    ),
    (
        "Sick Leave Policy",
        "HR",
        "Employees who are unable to work due to illness should "
        "notify their manager before the beginning of the workday. "
        "For absences exceeding three consecutive working days, "
        "HR may request supporting documentation. Local employment "
        "requirements take precedence over this internal policy."
    ),
    (
        "Flexible Working Hours",
        "HR",
        "Employees may request adjusted start and finish times "
        "through their manager. The standard working day is eight "
        "hours excluding lunch. Remote employees must remain "
        "available during core hours from 10 AM to 4 PM."
    ),
    (
        "Employee Feedback and Performance",
        "HR",
        "Employees participate in regular one-to-one meetings "
        "with their manager. Formal performance reviews take place "
        "every six months. New employees receive additional "
        "feedback during onboarding and probation."
    ),
    (
        "Leave During Probation",
        "HR",
        "Employees may request annual leave during probation, "
        "subject to accrued entitlement and manager approval. "
        "The annual allowance is 25 paid vacation days. Requests "
        "should be submitted at least five working days in advance."
    ),
    (
        "Employee Records and Privacy",
        "HR",
        "Employees must keep their contact details and emergency "
        "contacts accurate. Changes should be communicated to HR. "
        "Personal employee information is accessible only to "
        "authorized personnel for legitimate business purposes."
    ),

    # WORKPLACE

    (
        "International Remote Work",
        "Workplace",
        "Employees may temporarily work from another country only "
        "after receiving written approval from their manager and HR. "
        "Requests must include destination, travel dates and intended "
        "working arrangements. Tax, immigration and information "
        "security requirements must be reviewed before approval."
    ),
    (
        "Hybrid Workplace Guidelines",
        "Workplace",
        "Hybrid employees coordinate office attendance with their "
        "department manager. Office attendance depends on team "
        "requirements and available workspace. Employees must book "
        "meeting rooms through approved internal systems."
    ),
    (
        "Office Access and Visitors",
        "Workplace",
        "Office employees receive an individual access card. "
        "Access cards must not be shared. Visitors must register "
        "with reception and remain accompanied by their host."
    ),
    (
        "Remote Workspace Safety",
        "Workplace",
        "Remote employees are responsible for maintaining a safe "
        "and suitable working environment. Workspaces should have "
        "adequate lighting, stable connectivity and appropriate "
        "ergonomic arrangements. Equipment needs may be submitted "
        "through the standard equipment request process."
    ),

    # INFORMATION SECURITY

    (
        "Password Management Policy",
        "Security",
        "Corporate passwords must contain at least 12 characters "
        "and must not be reused across personal and company accounts. "
        "Employees should use the approved password manager. "
        "Suspected password compromise must be reported to IT."
    ),
    (
        "Multi-Factor Authentication",
        "Security",
        "MFA is mandatory for corporate email, source repositories, "
        "VPN and other sensitive systems. Employees must activate "
        "MFA during onboarding. Lost authentication devices must "
        "be reported immediately to the IT support team."
    ),
    (
        "VPN and Secure Remote Access",
        "Security",
        "Employees must use the approved corporate VPN when "
        "accessing restricted internal resources remotely. "
        "Public or shared computers must not be used for corporate "
        "work. Access permissions are based on assigned roles."
    ),
    (
        "Security Incident Reporting",
        "Security",
        "Suspected security incidents, phishing messages, lost "
        "devices and unauthorized access must be reported to IT "
        "security immediately. Employees should preserve relevant "
        "evidence and follow instructions from the security team."
    ),
    (
        "Data Classification Policy",
        "Security",
        "Company data is classified as Public, Internal, "
        "Confidential or Restricted. Employees must use approved "
        "storage systems appropriate to the data classification. "
        "Restricted information must not be shared externally "
        "without documented authorization."
    ),
    (
        "Production System Access",
        "Security",
        "Production access requires completed security training, "
        "active MFA, an approved access request and authorization "
        "from the relevant system owner. Access is granted "
        "according to the principle of least privilege."
    ),

    # IT AND EQUIPMENT

    (
        "Remote Employee Equipment",
        "IT",
        "Remote employees receive a company laptop and essential "
        "accessories necessary for their assigned role. Additional "
        "monitors, keyboards, mice, headsets and ergonomic equipment "
        "may be requested with a business justification. "
        "Additional equipment requires manager approval."
    ),
    (
        "Equipment Request Procedure",
        "IT",
        "Employees must specify the requested equipment and the "
        "business reason. Submitted requests initially receive "
        "Pending status. The department manager reviews the "
        "request before IT arranges procurement or delivery. "
        "Submitting a request does not guarantee approval."
    ),
    (
        "Software Installation and Licensing",
        "IT",
        "Employees may install only approved software on company "
        "devices. Additional software licenses require a business "
        "justification and authorization from IT. Personal software "
        "licenses should not be used for company projects."
    ),
    (
        "IT Support and Maintenance",
        "IT",
        "Technical issues should be reported through the IT support "
        "channel. Requests should include the affected device, "
        "problem description and business impact. Employees must "
        "not arrange unauthorized repairs of company equipment."
    ),
    (
        "Equipment Return Policy",
        "IT",
        "Company-owned devices must be returned when employment "
        "ends or replacement equipment is issued. Employees should "
        "coordinate return arrangements with IT. Corporate data "
        "must be handled according to IT security instructions."
    ),

    # LEARNING AND DEVELOPMENT

    (
        "Mandatory Onboarding Training",
        "Training",
        "New employees must complete company orientation and "
        "information security training during their first week. "
        "Department-specific training must be completed according "
        "to the assigned onboarding checklist."
    ),
    (
        "Professional Certification Support",
        "Training",
        "Employees may request support for professional "
        "certifications relevant to their role. Requests must "
        "include the certification name, estimated cost and "
        "expected business benefit. Manager approval is required "
        "before any financial commitment."
    ),
    (
        "Mentorship Program",
        "Training",
        "New employees may be assigned an onboarding mentor "
        "from their department. Mentors help employees understand "
        "internal procedures, tools and professional expectations. "
        "Employees are encouraged to meet their mentor weekly "
        "during the first month."
    ),
    (
        "Training Rescheduling",
        "Training",
        "Employees who cannot attend a scheduled training session "
        "should notify the organizer and request an alternative "
        "session. Mandatory first-week training should be "
        "rescheduled within the required onboarding period."
    ),

    # FINANCE

    (
        "Business Expense Reimbursement",
        "Finance",
        "Business expenses must be supported by receipts and "
        "a clear explanation of the business purpose. Expenses "
        "requiring prior approval must be authorized before "
        "purchase. Reimbursement requests should be submitted "
        "within 30 calendar days."
    ),
    (
        "Business Travel Policy",
        "Finance",
        "Business travel requires advance approval from the "
        "department manager. Employees should use approved "
        "booking arrangements and retain all relevant receipts. "
        "Personal travel expenses are not reimbursable."
    ),
    (
        "Payroll and Payment Information",
        "Finance",
        "Employees must provide accurate payment information "
        "through authorized HR channels. Salary payments follow "
        "the applicable employment agreement and local payroll "
        "schedule. Payment discrepancies should be reported "
        "to the payroll team."
    ),

    # ONBOARDING

    (
        "First Day Checklist",
        "Onboarding",
        "During their first working day, employees should verify "
        "their profile, activate corporate accounts, meet their "
        "manager and review the onboarding checklist. Access "
        "or equipment problems should be reported immediately."
    ),
    (
        "First Week Expectations",
        "Onboarding",
        "During the first week, employees must complete mandatory "
        "training, review core policies, configure required tools "
        "and attend introductory meetings. Managers should conduct "
        "a first-week progress review."
    ),
    (
        "30-Day Development Review",
        "Onboarding",
        "The 30-day review focuses on role familiarity, team "
        "integration and development goals. It is a follow-up "
        "activity after the mandatory 14-day onboarding checklist. "
        "Employees should discuss remaining knowledge gaps "
        "with their manager."
    ),

    # COMPLIANCE

    (
        "Code of Conduct",
        "Compliance",
        "Employees must maintain professional and respectful "
        "behavior. Discrimination, harassment and conflicts "
        "of interest must be reported through appropriate "
        "HR or compliance channels."
    ),
    (
        "Confidentiality and Intellectual Property",
        "Compliance",
        "Employees must protect confidential company information "
        "and respect intellectual property rights. Internal "
        "documents and source code must not be disclosed to "
        "unauthorized third parties. Confidentiality obligations "
        "continue after employment ends."
    ),
]


def seed_extended_database():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    today = date.today()

    try:

        completion_targets = {}

        # Add employees without deleting existing profiles.

        for (
            name, username, role, department,
            location, work_format, days_ago,
            completed_count
        ) in EMPLOYEES:

            email = f"{username}@example.com"

            employee = db.query(Employee).filter_by(
                email=email
            ).first()

            if employee is None:

                employee = Employee(
                    name=name,
                    email=email,
                    role=role,
                    department=department,
                    location=location,
                    work_format=work_format,
                    start_date=today - timedelta(days=days_ago)
                )

                db.add(employee)
                db.flush()

            completion_targets[employee.id] = completed_count

        employees = db.query(Employee).all()

        for employee in employees:

            start = employee.start_date or today

            # Existing employees retain their real task statuses.

            target = completion_targets.get(employee.id, 0)

            tasks = list(GENERAL_TASKS)

            for index, title in enumerate(
                DEPARTMENT_TASKS.get(employee.department, [])
            ):
                tasks.append((
                    title,
                    "Department",
                    "Medium",
                    5 + index,
                    f"Complete department-specific activity: {title}."
                ))

            for index, (
                title, category, priority, day_offset,
                description
            ) in enumerate(tasks):

                existing = db.query(OnboardingTask).filter_by(
                    employee_id=employee.id,
                    title=title
                ).first()

                if existing is not None:
                    continue

                deadline = start + timedelta(days=day_offset)

                status = "Pending"

                if index < target:
                    status = "Completed"

                elif index == target and target > 0:
                    status = "In Progress"

                db.add(
                    OnboardingTask(
                        employee_id=employee.id,
                        title=title,
                        description=description,
                        category=category,
                        priority=priority,
                        status=status,
                        deadline=deadline
                    )
                )

            # Training sessions.

            training_items = [
                ("Company Orientation", 60),
                ("Information Security Essentials", 60),
                (
                    DEPARTMENT_TRAINING.get(
                        employee.department,
                        "Department Introduction"
                    ),
                    90
                ),
                ("Onboarding Review and Development", 45)
            ]

            for index, (title, duration) in enumerate(
                training_items
            ):

                existing = db.query(TrainingSession).filter_by(
                    employee_id=employee.id,
                    title=title
                ).first()

                if existing is not None:
                    continue

                completed = target >= (index + 1) * 3

                session_date = (
                    start + timedelta(days=index)
                    if completed
                    else today + timedelta(days=index + 1)
                )

                scheduled_at = datetime.combine(
                    session_date,
                    datetime.min.time()
                ).replace(hour=10 + index)

                db.add(
                    TrainingSession(
                        employee_id=employee.id,
                        title=title,
                        description=(
                            f"{title} for {employee.role} "
                            "at NovaTech Solutions."
                        ),
                        scheduled_at=scheduled_at,
                        duration_minutes=duration,
                        status=(
                            "Completed"
                            if completed
                            else "Scheduled"
                        )
                    )
                )

            # Equipment requests.

            equipment_items = [
                (
                    "Laptop",
                    "Required for daily work",
                    "Approved" if target >= 3 else "Pending"
                ),
                (
                    "External Monitor",
                    "Additional workspace for role-specific activities",
                    "Approved" if target >= 6 else "Pending"
                ),
                (
                    "USB-C Docking Station",
                    "Connecting workplace peripherals",
                    "Rejected" if employee.id % 5 == 0
                    else "Pending"
                )
            ]

            for equipment, reason, status in equipment_items:

                existing = db.query(EquipmentRequest).filter_by(
                    employee_id=employee.id,
                    equipment=equipment
                ).first()

                if existing is not None:
                    continue

                db.add(
                    EquipmentRequest(
                        employee_id=employee.id,
                        equipment=equipment,
                        reason=reason,
                        status=status
                    )
                )

        # Add corporate knowledge base documents.

        for title, category, content in NEW_POLICIES:

            existing = db.query(CompanyPolicy).filter_by(
                title=title
            ).first()

            if existing is not None:
                continue

            db.add(
                CompanyPolicy(
                    title=title,
                    category=category,
                    content=content
                )
            )

        db.commit()

        counts = {
            "Employees": db.query(Employee).count(),
            "Onboarding tasks": db.query(OnboardingTask).count(),
            "Training sessions": db.query(TrainingSession).count(),
            "Equipment requests": db.query(EquipmentRequest).count(),
            "Company policies": db.query(CompanyPolicy).count()
        }

        print("=" * 50)
        print("FlowMate extended database initialized!")
        print("=" * 50)

        for label, count in counts.items():
            print(f"{label}: {count}")

        print("-" * 50)
        print("Total records:", sum(counts.values()))
        print("Existing records preserved.")

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


if __name__ == "__main__":
    seed_extended_database()
