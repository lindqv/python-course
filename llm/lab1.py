import ollama

MODEL = "llama3.2"

response = ollama.chat(model=MODEL, messages=[{
    "role": "user", 
    "content": "Explain what a large language model is in two sentences."}])

print(response.message.content)