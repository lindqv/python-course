from pydantic import BaseModel, ValidationError
from typing import Literal, List, Optional
import ollama
from pathlib import Path
import pandas as pd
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

def extract_job(text: str) -> JobAd:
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
            return job_ad
        except ValidationError:
            if attempt == 1:
                return None

def read_file(path: str) -> str:
    with open(path, mode="r", encoding="utf-8") as file:
        return file.read()

def read_csv_file(path: str) -> pd.DataFrame:
    return pd.read_csv(path)

def compare_labels(job: JobAd, label):
    score = 0
    keys_to_check = ["level", "remote", "must_have"]
    job_dictionary = job.model_dump()
    for key in keys_to_check:
        key_exists = key in label.columns
        print(key_exists)
        if key_exists:
            print("Label", label[key])
            print("Job ad", job_dictionary[key])
            if key == "must_have":
                for skill in job_dictionary[key]:
                    if skill in label[key]:
                        score += 1
            else:
                if label[key] == job_dictionary[key]:
                    score += 1
    return score

def calculate_total(label: pd.DataFrame) -> int:
    total = 0
    keys_to_check = ["level", "remote", "must_have"]
    keys_with_lists = ["must_have"]
    for key in keys_to_check:
        if key in keys_with_lists:
            items = label[key].item().split(";")
            total += len(items)
        else:
            total += 1
    return total


def main():
    job_labels = read_csv_file(f"{PROJECT_DATA_PATH}/job_labels.csv")
    
    job_ad_directory = f"{PROJECT_DATA_PATH}/job_ads"
    for job_file_name in os.listdir(job_ad_directory):
        file_content = read_file(f"{job_ad_directory}/{job_file_name}")
        job = extract_job(file_content)
        if job:
            print(job)
            job_label = job_labels[job_labels["file"] == job_file_name]
            #print("Score", compare_labels(job, job_label))
            print("Total", calculate_total(job_label))
        else:
            print("Error: No job was extracted")

main()