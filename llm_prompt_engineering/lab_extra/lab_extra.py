from pathlib import Path
import ollama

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

summarise_messages()