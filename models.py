from database import Base
from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey
import datetime

class JobApplication(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True)
    user_id = Column(ForeignKey("users.id"))
    company = Column(String, nullable=False)
    role = Column(String, nullable=False)
    status = Column(String, nullable=False)
    date_applied = Column(Date, default=datetime.date.today)
    interview_stage = Column(String, default="none")
    notes = Column(Text, nullable=True)

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
