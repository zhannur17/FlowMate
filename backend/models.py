from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Date
)
from sqlalchemy.orm import relationship

from backend.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    role = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    location = Column(String(100), nullable=False)
    work_format = Column(String(50), default="Remote")
    start_date = Column(Date, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    tasks = relationship(
        "OnboardingTask",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    training_sessions = relationship(
        "TrainingSession",
        back_populates="employee",
        cascade="all, delete-orphan"
    )

    equipment_requests = relationship(
        "EquipmentRequest",
        back_populates="employee",
        cascade="all, delete-orphan"
    )


class OnboardingTask(Base):
    __tablename__ = "onboarding_tasks"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    title = Column(String(200), nullable=False)
    description = Column(Text)
    category = Column(String(100), default="General")
    priority = Column(String(20), default="Medium")
    status = Column(String(30), default="Pending")
    deadline = Column(Date)
    created_at = Column(DateTime(timezone=True), default=utc_now)

    employee = relationship(
        "Employee",
        back_populates="tasks"
    )


class TrainingSession(Base):
    __tablename__ = "training_sessions"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    title = Column(String(200), nullable=False)
    description = Column(Text)
    scheduled_at = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer, default=60)
    status = Column(String(30), default="Scheduled")

    employee = relationship(
        "Employee",
        back_populates="training_sessions"
    )


class EquipmentRequest(Base):
    __tablename__ = "equipment_requests"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=False
    )

    equipment = Column(String(150), nullable=False)
    reason = Column(Text)
    status = Column(String(30), default="Pending")
    requested_at = Column(DateTime(timezone=True), default=utc_now)

    employee = relationship(
        "Employee",
        back_populates="equipment_requests"
    )


class CompanyPolicy(Base):
    __tablename__ = "company_policies"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now)