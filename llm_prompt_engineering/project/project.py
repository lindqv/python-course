from pydantic import BaseModel, ValidationError
from typing import Literal, List, Optional
import ollama
from pathlib import Path
import os


MODEL = "llama3.2"
DATA = Path(__file__).parent # the folder this .py file is in
PROJECT_DATA_FOLDER_NAME = "project_files"
PROJECT_DATA_PATH = f"{DATA}/{PROJECT_DATA_FOLDER_NAME}"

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

def main():
    directory = f"{PROJECT_DATA_PATH}/job_ads"
    for file_name in os.listdir(directory):
        if file_name.endswith(".txt"):
            file = open(f"{directory}/{file_name}")
            file_content = file.read()
            file.close()

            job = extract_job(file_content)
            if job:
                print(job)
            else:
                print("Error: No job was extracted")

main()