
from datetime import date, datetime, timedelta

from backend.database import Base, engine, SessionLocal
from backend.models import (
    Employee,
    OnboardingTask,
    TrainingSession,
    EquipmentRequest,
    CompanyPolicy
)


def seed_database():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        if db.query(Employee).first():
            print("Demo data already exists.")
            return

        today = date.today()

        employees = [
            Employee(
                name="Alex Morgan",
                email="alex@example.com",
                role="Software Engineer",
                department="Engineering",
                location="Astana",
                work_format="Remote",
                start_date=today
            ),
            Employee(
                name="Emma Wilson",
                email="emma@example.com",
                role="HR Specialist",
                department="Human Resources",
                location="London",
                work_format="Office",
                start_date=today
            ),
            Employee(
                name="Daniel Kim",
                email="daniel@example.com",
                role="Data Analyst",
                department="Analytics",
                location="Berlin",
                work_format="Hybrid",
                start_date=today
            )
        ]

        db.add_all(employees)
        db.flush()

        general_tasks = [
            ("Complete employee profile", "HR", "High"),
            ("Review company policies", "HR", "High"),
            ("Complete security training", "Training", "High"),
            ("Set up work equipment", "IT", "Medium"),
            ("Meet your team", "Social", "Medium"),
            ("Attend company orientation", "Training", "High"),
            ("Complete first-week review", "HR", "Medium")
        ]

        role_tasks = {
            "Software Engineer": [
                "Configure development environment",
                "Review engineering documentation",
                "Meet engineering manager"
            ],
            "HR Specialist": [
                "Review recruitment procedures",
                "Learn the HR management system",
                "Meet HR department"
            ],
            "Data Analyst": [
                "Review data governance policies",
                "Configure analytics tools",
                "Meet analytics team"
            ]
        }

        for employee in employees:
            for index, (title, category, priority) in enumerate(
                general_tasks
            ):
                db.add(
                    OnboardingTask(
                        employee_id=employee.id,
                        title=title,
                        description=f"Complete: {title}",
                        category=category,
                        priority=priority,
                        status="Completed" if index < 2 else "Pending",
                        deadline=today + timedelta(days=index)
                    )
                )

            for title in role_tasks[employee.role]:
                db.add(
                    OnboardingTask(
                        employee_id=employee.id,
                        title=title,
                        description=f"Role-specific task: {title}",
                        category="Department",
                        priority="Medium",
                        status="Pending",
                        deadline=today + timedelta(days=5)
                    )
                )

            db.add(
                TrainingSession(
                    employee_id=employee.id,
                    title="Company Orientation",
                    description="Introduction to NovaTech Solutions.",
                    scheduled_at=datetime.combine(
                        today + timedelta(days=1),
                        datetime.min.time()
                    ).replace(hour=10),
                    duration_minutes=60,
                    status="Scheduled"
                )
            )

            db.add(
                EquipmentRequest(
                    employee_id=employee.id,
                    equipment="Laptop",
                    reason="Required for daily work",
                    status="Pending"
                )
            )

        policies = [
            CompanyPolicy(
                title="Working Hours",
                category="HR",
                content=(
                    "Standard working hours are Monday to Friday, "
                    "9:00 AM to 6:00 PM local time, including "
                    "a one-hour lunch break."
                )
            ),
            CompanyPolicy(
                title="Remote Work Policy",
                category="HR",
                content=(
                    "Remote employees may work from an approved "
                    "location. Employees must remain available "
                    "during core hours from 10 AM to 4 PM."
                )
            ),
            CompanyPolicy(
                title="Annual Leave Policy",
                category="HR",
                content=(
                    "Employees receive 25 paid vacation days "
                    "per year. Leave requests must be submitted "
                    "at least five working days in advance."
                )
            ),
            CompanyPolicy(
                title="Equipment Policy",
                category="IT",
                content=(
                    "The company provides a laptop and essential "
                    "work accessories. Additional equipment "
                    "requires manager approval."
                )
            ),
            CompanyPolicy(
                title="Information Security",
                category="Security",
                content=(
                    "Employees must use multi-factor authentication, "
                    "strong passwords and approved company software. "
                    "Security training is mandatory."
                )
            ),
            CompanyPolicy(
                title="Onboarding Policy",
                category="HR",
                content=(
                    "All new employees must complete their "
                    "onboarding checklist within 14 days. "
                    "Mandatory training must be completed "
                    "during the first week."
                )
            ),
            CompanyPolicy(
                title="Training and Development",
                category="Training",
                content=(
                    "Employees receive access to internal training "
                    "resources. Additional professional courses "
                    "may be requested through the department manager."
                )
            )
        ]

        db.add_all(policies)
        db.commit()

        print("FlowMate demo database initialized!")
        print("Employees:", db.query(Employee).count())
        print("Onboarding tasks:", db.query(OnboardingTask).count())
        print("Training sessions:", db.query(TrainingSession).count())
        print("Equipment requests:", db.query(EquipmentRequest).count())
        print("Company policies:", db.query(CompanyPolicy).count())

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
