from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import config

Base = declarative_base()

class Group(Base):
    __tablename__ = 'groups'
    
    id = Column(Integer, primary_key=True)
    chat_id = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Flexible deadline settings
    deadline_hour = Column(Integer, default=18)  # Default 18:00
    deadline_minute = Column(Integer, default=0)  # Default :00
    timezone = Column(String, default='Asia/Tashkent')  # Group-specific timezone
    
    assignments = relationship("Assignment", back_populates="group")
    reports = relationship("Report", back_populates="group")

class Assignment(Base):
    __tablename__ = 'assignments'
    
    id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey('groups.id'), nullable=False)
    user_id = Column(String, nullable=False)
    username = Column(String)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    assigned_at = Column(DateTime, default=datetime.utcnow)
    assigned_by = Column(String, nullable=False)  # Admin user ID
    
    group = relationship("Group", back_populates="assignments")
    reports = relationship("Report", back_populates="assignment")

class Report(Base):
    __tablename__ = 'reports'
    
    id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey('groups.id'), nullable=False)
    assignment_id = Column(Integer, ForeignKey('assignments.id'), nullable=False)
    report_date = Column(String, nullable=False)  # YYYY-MM-DD format
    submitted_at = Column(DateTime, default=datetime.utcnow)
    message_text = Column(String, nullable=False)
    message_id = Column(String)
    
    group = relationship("Group", back_populates="reports")
    assignment = relationship("Assignment", back_populates="reports")

class NotificationLog(Base):
    __tablename__ = 'notification_logs'
    
    id = Column(Integer, primary_key=True)
    group_id = Column(Integer, ForeignKey('groups.id'), nullable=False)
    assignment_id = Column(Integer, ForeignKey('assignments.id'), nullable=False)
    report_date = Column(String, nullable=False)
    notification_type = Column(String, nullable=False)  # 'warning', 'missed'
    sent_at = Column(DateTime, default=datetime.utcnow)

# Database setup
engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    Base.metadata.create_all(bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_db_session():
    return SessionLocal()
