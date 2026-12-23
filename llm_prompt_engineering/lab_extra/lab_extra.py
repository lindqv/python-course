from pathlib import Path
import ollama
import json
from pydantic import BaseModel, ValidationError
from typing import Literal

MODEL = "llama3.2"
DATA = Path(__file__).parent # the folder this .py file is in
DATA_FOLDER_NAME = "brightline"
DATA_PATH = f"{DATA}/{DATA_FOLDER_NAME}"

def ask(prompt, system=None, temperature=0.7):
    """Send one prompt to the model and return the answer as text."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(model=MODEL, messages=messages, options={"temperature": temperature})
    return response.message.content

def summarise(text):
    prompt = f"""
    Give a one sentence summary of the message that follows.
    ###
    Message to summarise:
    {text}"""
    return ask(prompt)

def summarise_messages(file_name="customer_messages.txt"):
    message_file = open(f"{DATA_PATH}/{file_name}")
    all_messages = message_file.read()
    messages = all_messages.split("---")
    for message in messages:
        print(summarise(message))
    message_file.close()

def json_summary(text):
    prompt = f"""
    Extract the customer's name, bike type, and problem from the customer message that follows.
    ###
    Message to summarise:
    {text}"""
    response = ollama.chat(model=MODEL, 
                           messages=[{"role": "user", "content": prompt}],
                           format="json")
    return json.loads(response.message.content)

def first_message_json(file_name="customer_messages.txt"):
    message_file = open(f"{DATA_PATH}/{file_name}")
    all_messages = message_file.read()
    messages = all_messages.split("---")
    first_message = messages[0]
    print(json_summary(first_message))
    message_file.close()

class Ticket(BaseModel):
    category: Literal["booking", "repair", "complaint", "damage", "other"]
    urgency: int # 1-5
    customer_name: str | None
    summary: str

def json_schema_summary(text):
    prompt = f"""
    Extract the category, urgency, customer and a one sentence summary for the customer message that follows.
    ###
    Message to summarise:
    {text}"""
    response = ollama.chat(model=MODEL, 
                           messages=[{"role": "user", "content": prompt}],
                           format=Ticket.model_json_schema())
    for attempt in range(2):
        try:
            ticket = Ticket.model_validate_json(response.message.content)
            return ticket.model_dump_json()
        except ValidationError:
            if attempt == 1:
                return None


def messages_json(file_name="customer_messages.txt"):
    message_file = open(f"{DATA_PATH}/{file_name}")
    all_messages = message_file.read()
    messages = all_messages.split("---")
    for message in messages:
        print(json_schema_summary(message))
    message_file.close()

messages_json()

