from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from main import search_and_summarize, generate_email_html_subject, send_email
import os

app = FastAPI()

class QueryRequest(BaseModel):
    query: str
    to_email: EmailStr

@app.post("/send-summary/")
async def send_summary(request: QueryRequest):
    try:
        summary_html = search_and_summarize(request.query)
        email_data = generate_email_html_subject(summary_html)

        send_email(
            subject=email_data["subject"],
            html_content=email_data["html"],
            to_email=request.to_email,
             from_email=os.getenv("FROM_EMAIL", "socialwork0305@gmail.com")
        )

        return {"status": "success", "message": f"Summary sent to {request.to_email}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
