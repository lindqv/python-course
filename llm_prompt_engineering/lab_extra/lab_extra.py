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

def get_company_info():
    info = ""
    file_names = ["booking_and_cancellation.txt", "damage_and_theft.txt", "delivery.txt", 
                  "membership.txt", "opening_hours.txt", "rental_prices.txt", "repairs.txt"]
    for file_name in file_names:
        file = open(f"{DATA_PATH}/{file_name}")
        info += file.read()
        info += "\n"
        file.close()
    return info

def write_reply(ticket):
    prompt = f"""
    Write an email to reply to the customer that created the following customer support ticket:
    {ticket}
    """
    
    system = f"""
    You are a writing expert, specialised in writing customer support emails.
    You are employed at Brightline Bike Shop.
    ###
    Task:
    Write emails in response to customer support tickets.

    ###
    Format:
    Write emails with a helpful, kind, and calm tone. 
    The length should be at most 3 paragraphs.
    Do not add any placeholders in the email signature.

    ### 
    Context:
    Company info, guidelines, and policies:
    {get_company_info()}
    ###
    Constraints: 
    Do not add any information that is not already provided. 
    If there is information missing, ask a follow up question.
    All answers must be in line with the company's support guidelines and policies.
    Do not give out discounts unless indicated by the policies.
    """
    return ask(prompt, system)

def check_reply(reply):
    prompt = f"""
    Check if this email response is in accordance to company info, guidelines and policies:
    {reply}
    """
    
    system = f"""
    You are customer support employee Brightline Bike Shop.
    ###
    Task:
    Check that each sentence of customer service email replies 
    is in accordance with the company info, guidelines and policies.

    ###
    Format:
    A list of every sentence that the policy does NOT support.
    Respond 'OK' if everything is supported.

    ### 
    Context:
    Company info, guidelines, and policies:
    {get_company_info()}
    """
    return ask(prompt, system)

def create_ticket_write_reply(file_name="customer_messages.txt"):
    message_file = open(f"{DATA_PATH}/{file_name}")
    all_messages = message_file.read()
    messages = all_messages.split("---")
    for message in messages:
        ticket = json_schema_summary(message)
        if ticket:
            reply = write_reply(ticket)
            print("Ticket:", ticket)
            print("Reply:", reply)
            print("Self-check:", check_reply(reply))
        else:
            print("No ticket was created.")
    message_file.close()


create_ticket_write_reply()

