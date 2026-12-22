from pathlib import Path
import ollama

MODEL = "llama3.2"
DATA = Path(__file__).parent # the folder this .py file is in

def ask(prompt, system=None, temperature=0.7):
    """Send one prompt to the model and return the answer as text."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = ollama.chat(model=MODEL, messages=messages, options={"temperature": temperature})
    return response.message.content

print(ask("Write about bikes."))
print(ask("Write about bikes for a bike rental shop info page. " \
    "Include useful information for prospective customers. " \
    "Write in a bullet point format with at most 5 bullet points."))