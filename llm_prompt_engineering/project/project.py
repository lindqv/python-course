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

class Experience(BaseModel):
    role: str
    place: str
    start_year: int
    end_year: int

class Profile(BaseModel):
    name: str
    skills: List[str]
    experience: List[Experience]
    education: List[str]

def extract_job(text: str) -> JobAd:
    prompt = f"""
Extract information from the following job ad.
###
Example job ad:
Python Developer - XYZ Software

As a Python Developer at XYZ Software you will build software as a part of a cross-functional team. 
You will design, build and maintain readable and testable Python services.

For this role we are looking for someone with at least 4 years of experience as a Python developer.

Must have: Python, Git, SQL.
Nice to have: Data pipelines, Rust.

This is a remote job.

Response to example:
title='Python Developer' company='XYZ Software' level='mid' remote='remote' must_have=['Python', 'Git', 'SQL'] nice_to_have=['Data pipelines', 'Rust'] salary=None deadline=None
### 
Definitions:
Must-have: Skills mentioned in the job ad as requirements that must be fulfilled to be eligible for the role.
Nice-to-have: Optional, bonus skills mentioned in the job ad that are not a must-have. Having these skills makes for a stronger candidate, but they are not required for the role.
###
Format:
Use None if a string value is unspecified. 
Do not use string values like "unknown", "unspecified", "none specified".

Specify salaries as a number followed by a currency. 
Use the same spacing formatting for the number as it has in the job ad.

For must-have skills, use as few words as possible for each skill.

If the job ad does not specify any must-have or nice-to-have skills, do not add any.
Every extracted skill must be mentioned in the job ad.
###
Job ad to extract information from:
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

def extract_profile(text: str) -> Profile:
    prompt = f"""
Your task is to extract profile information from a CV.
###
Example:
Amelia Mills
Data engineer and Python developer

Skills
Python, SQL, Java, Git, CI/CD, Azure, Docker, REST APIs

Experience
2021-2025: Python Software developer, XYZ Software
2019-2020: Java Software developer, J Consulting Group

Education
2025: Data engineering course (6 months).
2019: Bachelor in Computer Science.

Languages
English (fluent)
Swedish (fluent)

Profile result:
name='Amelia Mills' skills=['Python', 'SQL', 'Java', 'Git', 'CI/CD', 'Azure', 'Docker', 'REST APIs'] 
experience=[Experience(role='Python Software developer', place='XY Software', start_year=2021, end_year=2025), Experience(role='Java Software Developer', place='J Consulting Group', start_year=2019, end_year=2020)] 
education=['Data engineering course (6 months)', 'Bachelor in Computer Science']
###
CV to extract information from:
{text}
"""
    response = ollama.chat(model=MODEL, 
                           messages=[{"role": "user", "content": prompt}],
                           format=Profile.model_json_schema(),
                           options={"temperature": 0}
                           )
    
    for attempt in range(2):
        try:
            profile = Profile.model_validate_json(response.message.content)
            return profile
        except ValidationError:
            if attempt == 1:
                return None

def read_file(path: str) -> str:
    with open(path, mode="r", encoding="utf-8") as file:
        return file.read()

def read_csv_file(path: str) -> pd.DataFrame:
    return pd.read_csv(path, keep_default_na=False)

def calculate_score(job: JobAd, label: pd.DataFrame) -> int:
    score = 0
    keys_to_check = ["level", "remote", "must_have"]
    keys_with_lists = ["must_have"]
    job_dictionary = job.model_dump()

    for key in keys_to_check:
        if key in label.columns:
            value = job_dictionary[key]
            target = label[key].item()
            if key in keys_with_lists:
                score += score_list(value, target)
            else:
                if value == target:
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

def count_invented_values(job: JobAd, label: pd.DataFrame) -> int:
    inventions = 0
    keys_to_check = ["salary", "deadline", "must_have"]
    keys_with_lists = ["must_have"]
    job_dictionary = job.model_dump()

    for key in keys_to_check:
        if key in label.columns:
            value = job_dictionary[key]
            target = label[key].item()
            if key in keys_with_lists:
                inventions += count_list(value, target)
            else:
                if value and not target:
                    inventions += 1
                    print("Value", value, "Target", target)
                elif value and target and value.lower() not in target.lower():
                    inventions += 1
                    print("Value", value, "Target", target)
    return inventions

def count_list(list: List[str], target: str) -> int:
    list_count = 0
    for skill in list:
        if skill.lower() not in target.lower():
            list_count += 1
            print("Skill", skill, "Target", target)
    return list_count

def main():
    job_labels = read_csv_file(f"{PROJECT_DATA_PATH}/job_labels.csv")
    job_ad_directory = f"{PROJECT_DATA_PATH}/job_ads"
    cv_directory = f"{PROJECT_DATA_PATH}/cvs"

    total_score = 0
    total_maximum = 0
    total_inventions = 0

    for cv_file_name in os.listdir(cv_directory):
        file_content = read_file(f"{cv_directory}/{cv_file_name}")
        profile = extract_profile(file_content)
        if profile:
            print(profile)
        else:
            print("Error: No profile was extracted")

    # for job_file_name in os.listdir(job_ad_directory):
    #     file_content = read_file(f"{job_ad_directory}/{job_file_name}")
    #     job = extract_job(file_content)
    #     if job:
    #         print(job)
    #         job_label = job_labels[job_labels["file"] == job_file_name]
    #         score = calculate_score(job, job_label)
    #         maximum = calculate_maximum(job_label)
    #         inventions = count_invented_values(job, job_label)
    #         total_score += score
    #         total_maximum += maximum
    #         total_inventions += inventions

    #         print("Score", score)
    #         print("Maximum possible score", maximum)
    #         print("Inventions", inventions)
    #     else:
    #         print("Error: No job was extracted")
    
    # print("Total score for all job ads", total_score)
    # print("Maximum possible total", total_maximum)
    # print("Total inventions", total_inventions)


main()