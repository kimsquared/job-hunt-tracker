from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from database import Base, engine, SessionLocal
from models import JobApplication, User
from sqlalchemy.orm import Session
from auth import get_db, hash_password, verify_password, create_access_token, get_current_user
import datetime

app = FastAPI()
Base.metadata.create_all(bind=engine)

@app.get("/")
def root():
    return {"message": "Job Hunt Tracker API is live"}

class UserCreate(BaseModel):
    username: str
    password: str

class JobApplicationCreate(BaseModel):
    company: str
    role: str
    status: str
    date_applied: datetime.date = None
    interview_stage: str = "none"
    notes: str = None

class JobApplicationUpdate(BaseModel):
    company: str = None
    role: str = None
    status: str = None
    date_applied: datetime.date = None
    interview_stage: str = None
    notes: str = None

@app.get("/applications")
def get_applications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    applicaitons = db.query(JobApplication).filter(JobApplication.user_id == current_user.id).all()
    return applicaitons

@app.get("/applications/{application_id}")
def get_application(application_id: int, current_user: User = Depends(get_current_user),  db: Session = Depends(get_db)):
    application = db.query(JobApplication).filter(JobApplication.user_id == current_user.id, JobApplication.id == application_id).first()
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    return application

@app.post("/applications")
def create_application(application: JobApplicationCreate, current_user: User = Depends(get_current_user),  db: Session = Depends(get_db)):
    application = JobApplication(company=application.company, user_id=current_user.id, role=application.role, status=application.status, date_applied=application.date_applied, interview_stage=application.interview_stage, notes=application.notes)
    db.add(application)
    db.commit()
    db.refresh(application)
    return application

@app.put("/applications/{application_id}")
def update_application(application_id: int, application: JobApplicationCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    old_application = db.query(JobApplication).filter(JobApplication.user_id == current_user.id, JobApplication.id == application_id).first()
    if not old_application:
        raise HTTPException(status_code=404, detail="Application not found")

    for field, value in application.model_dump().items():
        setattr(old_application, field, value)


    db.commit()
    db.refresh(old_application)
    return old_application

@app.delete("/applications/{application_id}")
def delete_applicaiton(application_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    old_application = db.query(JobApplication).filter(JobApplication.user_id == current_user.id, JobApplication.id == application_id).first()
    if not old_application:
        raise HTTPException(status_code=404, detail="Application not found")
    db.delete(old_application)
    db.commit()

    return {"message": "Deleted"}

@app.patch("/applications/{application_id}")
def patch_application(application_id: int, application: JobApplicationUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    old_application = db.query(JobApplication).filter(JobApplication.user_id == current_user.id, JobApplication.id == application_id).first()
    if not old_application:
        raise HTTPException(status_code=404, detail="Application not found")

    for field, value in application.model_dump(exclude_unset=True).items():
        setattr(old_application, field, value)


    db.commit()
    db.refresh(old_application)
    return old_application

@app.post("/register")
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user is not None:
        raise HTTPException(409)
    hashed_password = hash_password(user.password)
    new_user = User(username=user.username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

@app.post("/login")
def login_user(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == form_data.username).first()
    if existing_user is None:
        raise HTTPException(401)
    if not verify_password(form_data.password, existing_user.hashed_password):
        raise HTTPException(401)
    return {"access_token": create_access_token({"sub": form_data.username}), "token_type": "bearer"}

