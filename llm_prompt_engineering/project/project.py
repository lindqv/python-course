from pydantic import BaseModel, ValidationError
from typing import Literal, List, Optional
import ollama

MODEL = "llama3.2"

class JobAd(BaseModel):
    title: str
    company: str
    level: Literal["junior", "mid", "senior", "unknown"]
    remote: Literal["remote", "hybrid", "on-site", "unknown"]
    must_have: List[str]
    nice_to_have: Optional[List[str]]
    salary: str | None
    deadline: str | None

def extract_job(text):
    prompt = f"""
    Extract information from the following job ad.
    ###
    Job ad to extraxt information from:
    {text}"""
    response = ollama.chat(model=MODEL, 
                           messages=[{"role": "user", "content": prompt}],
                           format=JobAd.model_json_schema(),
                           options={"temperature": 0}
                           )
    
    for attempt in range(2):
        try:
            job_ad = JobAd.model_validate_json(response.message.content)
            return job_ad.model_dump_json()
        except ValidationError:
            if attempt == 1:
                return None