from pydantic import BaseModel, ValidationError
from typing import Literal, List, Optional, Dict, Any
from collections.abc import Callable
import ollama
from pathlib import Path
import pandas as pd
import os

MODEL = "llama3.2"
DATA = Path(__file__).parent # the folder this .py file is in
PROJECT_DATA_FOLDER_NAME = "project_files"
PROJECT_DATA_PATH = f"{DATA}/{PROJECT_DATA_FOLDER_NAME}"
EXTRACTION_TEMPERATURE = 0
COVER_LETTER_WRITING_TEMPERATURE = 0
COVER_LETTER_CHECKING_TEMPERATURE = 0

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

class SkillCheck(BaseModel):
    skill: str
    met: bool
    evidence: str

class RankedJob(BaseModel):
    job: JobAd
    skills_met: List[SkillCheck]
    score: float

def ask(user_prompt: str, system_prompt: str | None = None, temperature: float = 0, 
        format: Dict[str, Any] | None = None, validator: Callable | None = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": user_prompt})
    response = ollama.chat(model=MODEL, 
                           messages=messages, 
                           options={"temperature": temperature},
                           format=format
                           )
    if validator:
        for attempt in range(2):
            try:
                result = validator(response.message.content)
                return result
            except ValidationError:
                if attempt == 1:
                    return None
    else:
        return response.message.content

def extract_job(text: str, temperature: float = 0) -> JobAd:
    prompt = get_prompt("job_ad_prompt.txt", text)
    return ask(
        prompt,
        format=JobAd.model_json_schema(),
        validator=JobAd.model_validate_json,
        temperature=temperature
        )

def extract_profile(text: str, temperature: float = 0) -> Profile:
    prompt = get_prompt("profile_prompt.txt", text)
    return ask(
        prompt,
        format=Profile.model_json_schema(), 
        validator=Profile.model_validate_json,
        temperature=temperature
        )

def create_ranking(job_ads: List[JobAd], cv_text: str) -> List[RankedJob]:
    scores = []
    for job in job_ads:
        skill_checks = match(job, cv_text)
        skills_met = [skill for skill in skill_checks if skill.met]
        number_of_skills_met = len(skills_met)
        total_skills = len(skill_checks)
        try:
            score = number_of_skills_met / total_skills
        except ZeroDivisionError:
            score = 0
        scores.append(RankedJob(job=job, skills_met=skills_met, score=score))

    return sorted(scores, key=lambda x: x.score, reverse=True)

def print_top_jobs(ranking: List[RankedJob], number_of_jobs: int = 3):
    print("Top", number_of_jobs, "jobs")
    for n in range(number_of_jobs):
        print(f"{n+1}.")
        print("Job title:", ranking[n].job.title)
        print("Company:", ranking[n].job.company)
        print(f"Score: {ranking[n].score:.2f} %")
        for skill in ranking[n].skills_met:
            print_skill_evidence(skill)

def print_skill_evidence(skill: SkillCheck):
    print("Skill:", skill.skill)
    print("    Evidence:", skill.evidence)

def match(job: JobAd, cv_text: str) -> List[SkillCheck]:
    skill_checks = []
    for skill in job.must_have:
        skill_checks.append(check_single_skill(skill, cv_text))
    return skill_checks

def check_single_skill(skill: str, cv_text: str) -> SkillCheck:
    model_check = skill_check_model(skill, cv_text)
    if model_check.met:
        manual_check = skill_check_manual(skill, cv_text)
        if manual_check.met:
            return model_check
        else:
            return manual_check
    else:
        return model_check

def skill_check_model(skill_to_check: str, cv_text: str, temperature: float = 0) -> SkillCheck:
    text="Skill: " + skill_to_check + "\n" + "CV:" + "\n" + cv_text
    prompt = get_prompt("skill_check_prompt.txt", text)
    return ask(
        prompt,
        format=SkillCheck.model_json_schema(), 
        validator=SkillCheck.model_validate_json,
        temperature=temperature
        )

def skill_check_manual(skill_to_check: str, cv_text: str) -> SkillCheck:
    lines = cv_text.split("\n")
    for line in lines:
        if skill_to_check in line:
            return SkillCheck(skill=skill_to_check, met=True, evidence=line)

    return SkillCheck(skill=skill_to_check, met=False, evidence="")

def get_prompt(file_path: str, text: str | None = None) -> str:
    if not text:
        return read_file(file_path)
    else:
        return read_file(file_path) + "\n" + text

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

def get_cvs(cv_directory_path: str) -> List[str]:
    cvs = []
    for cv_file_name in os.listdir(cv_directory_path):
        cvs.append(read_file(f"{cv_directory_path}/{cv_file_name}"))
    return cvs

def get_job_ads_text(job_ad_directory: str) -> List[str]:
    job_ads = []
    for job_file_name in os.listdir(job_ad_directory):
        file_content = read_file(f"{job_ad_directory}/{job_file_name}")
        job_ads.append(file_content)
    return job_ads

def get_job_ad_filenames(job_ad_directory: str) -> List[str]:
    file_names = []
    for job_file_name in os.listdir(job_ad_directory):
        file_names.append(job_file_name)
    return file_names

def extract_all_job_ads(job_ad_directory: str, filenames: List[str], job_labels: pd.DataFrame, 
                        temperature: float = 0, verbose=True) -> List[JobAd]:
    job_ads = []
    total_score = 0
    total_maximum = 0
    total_inventions = 0

    for job_file_name in filenames:
        file_content = read_file(f"{job_ad_directory}/{job_file_name}")
        job = extract_job(file_content, temperature=temperature)
        if job:
            job_ads.append(job)
            job_label = job_labels[job_labels["file"] == job_file_name]
            score = calculate_score(job, job_label)
            maximum = calculate_maximum(job_label)
            inventions = count_invented_values(job, job_label)
            total_score += score
            total_maximum += maximum
            total_inventions += inventions

            if verbose:
                print("Score", score)
                print("Maximum possible score", maximum)
                print("Inventions", inventions)
        else:
            print("Error: No job was extracted")

    if verbose:
        print("Total score for all job ads", total_score)
        print("Maximum possible total", total_maximum)
        print("Total inventions", total_inventions)

    return job_ads

def extract_all_profiles(cvs: List[str], temperature: float = 0) -> List[Profile]:
    profiles = []
    for cv in cvs:
        profile = extract_profile(cv, temperature=temperature)
        if profile:
            profiles.append(profile)
        else:
            print("Error: No profile was extracted")
    return profiles

def print_profiles(profiles: List[Profile]):
    print("Profiles:")
    for profile in profiles:
        print(profile)

def find_text_job_ad(job_ad: JobAd, text_job_ads: List[str]) -> str:
    for text in text_job_ads:
        if job_ad.company in text and job_ad.title in text:
            return text
    return ""

def get_cover_letter_user_prompt(job_ad: str, cv_text: str, match_results: List[SkillCheck]) -> str:
    return f"""
Job ad:
{job_ad}

CV:
{cv_text}

Match information:
{match_results}
"""

def get_checker_user_prompt(cover_letter: str, cv_text: str) -> str:
    return f"""
Cover letter to check:
{cover_letter}

CV:
{cv_text}
"""

def write_cover_letter(job_ad: str, cv_text: str, match_results: List[SkillCheck], temperature: float = 0) -> str:
    user_prompt = get_cover_letter_user_prompt(job_ad, cv_text, match_results)
    system_prompt = get_prompt("cover_letter_system_prompt.txt")
    return ask(user_prompt, system_prompt, temperature=temperature)

def check_cover_letter_model(cover_letter: str, cv_text: str, temperature: float = 0) -> str | List[str]:
    user_prompt = get_checker_user_prompt(cover_letter, cv_text)
    system_prompt = get_prompt("checker_system_prompt.txt")
    return ask(user_prompt, system_prompt, temperature=temperature)

def check_cover_letter_manually(cover_letter: str, cv_text: str, job_ad: str) -> str:
    words = cover_letter.split(" ")
    if len(words) > 200:
        return "Too long"
    for word in words:
        if word.isnumeric():
            if word not in cv_text:
                print(f"Debug: {word} did not occur in cv")
            if word not in job_ad:
                print(f"Debug: {word} did not occur in job_ad")
            if word not in cv_text and word not in job_ad:
                print(f"Debug: {word} did not occur in job_ad or cv")
                return f"{word} did not occur in cv or ad"

    return "OK"

def check_cover_letter(cover_letter: str, cv_text: str, job_ad: str, temperature: float = 0):
    model_result = check_cover_letter_model(cover_letter, cv_text, temperature=temperature)
    manual_result = check_cover_letter_manually(cover_letter, cv_text, job_ad)

    if model_result == "OK" and manual_result == "OK":
        return "OK"
    else:
        reject_reasons = []
        for result in [model_result, manual_result]:
            if result != "OK":
                reject_reasons.append(result)
        return reject_reasons

def write_and_check_cover_letter(job_ad_text: str, cv: str, match_results: List[SkillCheck], 
                                 writing_temperature: float = 0, checking_temperature: float = 0, verbose=True):
    letter_with_result = {}
    cover_letter = write_cover_letter(job_ad_text, cv, match_results, temperature=writing_temperature)
    letter_with_result["letter"] = cover_letter
    check_result = check_cover_letter(cover_letter, cv, job_ad_text, temperature=checking_temperature)

    if verbose:
        print(cover_letter)
        print("Check result", check_result)
    
    if check_result == "OK":
        letter_with_result["status"] = "OK"
    else:
        cover_letter = write_cover_letter(job_ad_text, cv, match_results, temperature=writing_temperature)
        letter_with_result["letter"] = cover_letter
        check_result = check_cover_letter(cover_letter, cv, job_ad_text)
        
        if check_result == "OK":
            letter_with_result["status"] = "OK"
        else:
            letter_with_result["status"] = "needs a human"

        if verbose:
            print("Retried for cover letter, status result:", letter_with_result["status"])
    
    return letter_with_result

def print_cover_letters_for_tricky_ads(cv: str, match_results: List[SkillCheck]):
    job_ad_directory = f"{PROJECT_DATA_PATH}/job_ads"
    tricky_job_ads = ["07_atlas_ai_chatbot.txt", "08_orbit_python_junior_es.txt", "09_solace_tech_ninja.txt"]

    for job_file_name in tricky_job_ads:
        job_ad_text = read_file(f"{job_ad_directory}/{job_file_name}")
        write_and_check_cover_letter(job_ad_text, cv, match_results)

def debugging():
    cv_directory = f"{PROJECT_DATA_PATH}/cvs"
    job_ad_directory = f"{PROJECT_DATA_PATH}/job_ads"
    cvs = get_cvs(cv_directory)
    job_file_name = "01_greenleaf_junior_python.txt"
    job_ad_text = read_file(f"{job_ad_directory}/{job_file_name}")
    match_results = [SkillCheck(skill="Python", met=True, evidence="Skills: Python")]

    for cv in cvs:
        cover_letter = write_and_check_cover_letter(job_ad_text, cv, match_results)
        print(cover_letter)

def write_cover_letter_sample():
    job_ad_to_use = f"{PROJECT_DATA_PATH}/job_ads/01_greenleaf_junior_python.txt"
    cvs = get_cvs(f"{PROJECT_DATA_PATH}/cvs")

    job_ad_text = read_file(job_ad_to_use)
    job_ad = extract_job(job_ad_text, temperature=EXTRACTION_TEMPERATURE)

    for cv in cvs:
        match_results = [match(job_ad, cv)]
        write_and_check_cover_letter(job_ad_text, cv, match_results, verbose=True, 
                                     writing_temperature=COVER_LETTER_WRITING_TEMPERATURE, 
                                     checking_temperature=COVER_LETTER_CHECKING_TEMPERATURE)
        
        print("Cover letter with temperature", COVER_LETTER_WRITING_TEMPERATURE)


def main():
    job_labels = read_csv_file(f"{PROJECT_DATA_PATH}/job_labels.csv")
    job_ad_directory = f"{PROJECT_DATA_PATH}/job_ads"
    cv_directory = f"{PROJECT_DATA_PATH}/cvs"

    cvs = get_cvs(cv_directory)
    job_ads_text = get_job_ads_text(job_ad_directory)
    job_ad_filenames = get_job_ad_filenames(job_ad_directory)
    job_ads = extract_all_job_ads(job_ad_directory, job_ad_filenames, job_labels, 
                                  verbose=True, temperature=EXTRACTION_TEMPERATURE)
    profiles = extract_all_profiles(cvs, temperature=EXTRACTION_TEMPERATURE)

    print_profiles(profiles)
    cover_letters = []
    for cv in cvs:
        print("New CV")
        ranking = create_ranking(job_ads, cv)
        print_top_jobs(ranking)

        top_job_ad = ranking[0].job
        job_ad_text = find_text_job_ad(top_job_ad, job_ads_text)
        match_results = ranking[0].skills_met
        cover_letter = write_and_check_cover_letter(job_ad_text, cv, match_results, verbose=False, 
                                                    writing_temperature=COVER_LETTER_WRITING_TEMPERATURE, 
                                                    checking_temperature=COVER_LETTER_CHECKING_TEMPERATURE)
        cover_letters.append(cover_letter)

        print_cover_letters_for_tricky_ads(cv, match_results)

#write_cover_letter_sample()
check_cover_letter_manually(cover_letter="cover letter 3", cv_text="test", job_ad="hi 3 4")