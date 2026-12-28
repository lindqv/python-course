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
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
When the type "str | None" is used, use a string only when a value is specified. Use None otherwise.
###
Job ad to extraxt information from:
{text}
"""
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

def calculate_score(job: JobAd, label: pd.DataFrame):
    score = 0
    keys_to_check = ["level", "remote", "must_have"]
    keys_with_lists = ["must_have"]
    job_dictionary = job.model_dump()
    for key in keys_to_check:
        if key in label.columns:
            label_value = label[key].item()
            if key in keys_with_lists:
                score += score_list(job_dictionary[key], label_value)
            else:
                if job_dictionary[key] == label_value:
                    score += 1
    return score

def score_list(list: List[str], target: str) -> int:
    list_score = 0
    for skill in list:
        if skill in target:
            list_score += 1
    return list_score

def calculate_maximum(label: pd.DataFrame) -> int:
    maximum = 0
    keys_to_check = ["level", "remote", "must_have"]
    keys_with_lists = ["must_have"]
    for key in keys_to_check:
        if key in keys_with_lists:
            items = label[key].item().split(";")
            maximum += len(items)
        else:
            maximum += 1
    return maximum

def main():
    total_score = 0
    maximum_total = 0
    job_labels = read_csv_file(f"{PROJECT_DATA_PATH}/job_labels.csv")
    job_ad_directory = f"{PROJECT_DATA_PATH}/job_ads"
    for job_file_name in os.listdir(job_ad_directory):
        file_content = read_file(f"{job_ad_directory}/{job_file_name}")
        job = extract_job(file_content)
        if job:
            print(job)
            job_label = job_labels[job_labels["file"] == job_file_name]
            score = calculate_score(job, job_label)
            maximum = calculate_maximum(job_label)
            total_score += score
            maximum_total += maximum

            print("Score", score)
            print("Maximum possible score", maximum)
        else:
            print("Error: No job was extracted")
    print("Total score for all job ads", total_score)
    print("Maximum possible total", maximum_total)


main()