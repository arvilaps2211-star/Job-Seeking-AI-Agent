from fastapi import FastAPI, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import requests
import json
import os
from dotenv import load_dotenv
import uuid
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from job_scraper import JobScraper

# Load environment variables
load_dotenv()

app = FastAPI(title="AI Job Agent API v3.0", version="3.0")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5500", "http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize job scraper
job_scraper = JobScraper()

# Models
class JobSearch(BaseModel):
    keywords: str
    location: Optional[str] = None
    experience_level: Optional[str] = None
    job_type: Optional[str] = None

class SMSRequest(BaseModel):
    phone_number: str
    message: str
    job_id: Optional[str] = None

# Mock database for demo
search_history = []
sms_logs = []

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# Initialize Twilio client if credentials exist
twilio_client = None
if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
    try:
        twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        print("Twilio client initialized successfully")
    except Exception as e:
        print(f"Twilio initialization failed: {e}")

@app.get("/")
def read_root():
    return {"message": "AI Job Agent API v3.0", "status": "running", "timestamp": datetime.now().isoformat()}

@app.get("/api/health")
def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/search-jobs")
async def search_jobs(search: JobSearch):
    """Search for real jobs from multiple platforms"""
    try:
        # Store search history
        search_entry = {
            "id": str(uuid.uuid4()),
            "keywords": search.keywords,
            "location": search.location,
            "experience_level": search.experience_level,
            "timestamp": datetime.now().isoformat()
        }
        search_history.append(search_entry)
        
        # Get real jobs from scraping
        print(f"Searching for: {search.keywords} in {search.location}")
        jobs = job_scraper.search_all_platforms(search.keywords, search.location)
        
        # If no jobs found from scraping, return sample jobs
        if not jobs:
            jobs = get_sample_jobs(search.keywords, search.location)
        
        return {
            "success": True,
            "total_results": len(jobs),
            "jobs": jobs,
            "search_id": search_entry["id"],
            "keywords": search.keywords,
            "location": search.location
        }
        
    except Exception as e:
        print(f"Error in job search: {e}")
        # Return sample jobs in case of error
        jobs = get_sample_jobs(search.keywords, search.location)
        return {
            "success": False,
            "total_results": len(jobs),
            "jobs": jobs,
            "error": str(e),
            "note": "Showing sample data due to API limitations"
        }

@app.get("/api/validate-url")
async def validate_url(url: str = Query(...)):
    """Validate if a job URL is accessible"""
    try:
        response = requests.head(url, timeout=5, allow_redirects=True)
        return {
            "url": url,
            "is_valid": response.status_code < 400,
            "status_code": response.status_code,
            "final_url": response.url,
            "platform": detect_platform(url)
        }
    except requests.RequestException as e:
        return {
            "url": url,
            "is_valid": False,
            "status_code": 0,
            "error": str(e)
        }

@app.get("/api/sms-status")
def check_sms_status():
    """Check SMS service status"""
    has_twilio = twilio_client is not None
    status = "active" if has_twilio else "inactive"
    
    sms_accounts = [
        {"name": "AI Job Agent", "account": "AC2be911bf2ea50bc374865ca82", "status": status},
        {"name": "AI Job Agent", "account": "AC2be911bf2ea50bc37f4865ca82", "status": status},
        {"name": "AI Job Agent", "account": "AC1b9e911bf2ea50bc374865ca82", "status": status},
        {"name": "AI Job Agent", "account": "AC2be911bf2ea50bc374865ca82", "status": status},
        {"name": "AI Agent", "account": "AC2be911bf2ea50bc374865ca82", "status": status}
    ]
    
    return {
        "sms_available": has_twilio,
        "status": status,
        "accounts": sms_accounts,
        "twilio_number": TWILIO_PHONE_NUMBER if has_twilio else None
    }

@app.post("/api/send-sms")
async def send_sms(sms_request: SMSRequest):
    """Send SMS notification"""
    if not twilio_client:
        raise HTTPException(
            status_code=503,
            detail="SMS service not configured. Please add Twilio credentials to .env file"
        )
    
    try:
        # Validate phone number
        phone = sms_request.phone_number.strip()
        if not phone.startswith("+"):
            phone = "+91" + phone  # Default to India
        
        # Send SMS using Twilio
        message = twilio_client.messages.create(
            body=sms_request.message,
            from_=TWILIO_PHONE_NUMBER,
            to=phone
        )
        
        # Log SMS
        sms_log = {
            "id": message.sid,
            "phone_number": phone,
            "message": sms_request.message,
            "status": message.status,
            "sent_at": datetime.now().isoformat(),
            "job_id": sms_request.job_id
        }
        sms_logs.append(sms_log)
        
        return {
            "success": True,
            "message_id": message.sid,
            "status": message.status,
            "to": phone
        }
        
    except TwilioRestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SMS sending failed: {str(e)}")

@app.get("/api/job-platforms")
async def get_job_platforms():
    """Get available job platforms"""
    return {
        "platforms": [
            {"name": "LinkedIn", "url": "https://linkedin.com/jobs", "enabled": True},
            {"name": "Naukri", "url": "https://naukri.com", "enabled": True},
            {"name": "Indeed", "url": "https://indeed.com", "enabled": True},
            {"name": "Glassdoor", "url": "https://glassdoor.com", "enabled": False},
            {"name": "Monster", "url": "https://monster.com", "enabled": False}
        ]
    }

@app.get("/api/search-history")
def get_search_history(limit: int = 10):
    return {"history": search_history[-limit:]}

@app.post("/api/clear-history")
def clear_history():
    global search_history
    search_history = []
    return {"message": "Search history cleared successfully"}

def get_sample_jobs(keywords: str, location: str = None) -> List[Dict]:
    """Get sample jobs for demo purposes"""
    sample_jobs = [
        {
            "id": "1",
            "title": f"{keywords} Developer",
            "company": "Tech Solutions Inc",
            "location": location or "Remote",
            "experience": "2-4 years",
            "salary": "₹6-10 LPA",
            "description": f"Looking for a skilled {keywords} developer with strong problem-solving skills.",
            "skills": ["Python", "JavaScript", "React", "Node.js"],
            "apply_link": "https://www.linkedin.com/jobs/view/sample1",
            "platform": "LinkedIn",
            "match_score": 85,
            "posted_date": datetime.now().strftime('%Y-%m-%d')
        },
        {
            "id": "2",
            "title": f"Senior {keywords} Engineer",
            "company": "Digital Innovations",
            "location": location or "Bangalore",
            "experience": "3-5 years",
            "salary": "₹10-15 LPA",
            "description": f"Senior position for {keywords} development with cloud experience.",
            "skills": ["Python", "AWS", "Docker", "Kubernetes"],
            "apply_link": "https://www.naukri.com/job1",
            "platform": "Naukri",
            "match_score": 92,
            "posted_date": datetime.now().strftime('%Y-%m-%d')
        },
        {
            "id": "3",
            "title": f"{keywords} Intern",
            "company": "Startup XYZ",
            "location": location or "Remote",
            "experience": "0-1 years",
            "salary": "₹20-25k/month",
            "description": f"Internship opportunity for {keywords} enthusiasts.",
            "skills": ["Python", "Basic Programming", "Learning attitude"],
            "apply_link": "https://www.indeed.com/job/intern1",
            "platform": "Indeed",
            "match_score": 78,
            "posted_date": datetime.now().strftime('%Y-%m-%d')
        }
    ]
    return sample_jobs

def detect_platform(url: str) -> str:
    """Detect which platform the URL belongs to"""
    if "linkedin.com" in url:
        return "LinkedIn"
    elif "naukri.com" in url:
        return "Naukri"
    elif "indeed.com" in url:
        return "Indeed"
    elif "glassdoor.com" in url:
        return "Glassdoor"
    elif "monster.com" in url:
        return "Monster"
    else:
        return "Unknown"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)