import ollama

MODEL = "llama3.2"

query = "Explain what a large language model is in two sentences."
response = ollama.chat(model=MODEL, messages=[{
    "role": "user", 
    "content": query}])

print(response.message.content)
print("Tokens in prompt", response.prompt_eval_count)
print("Tokens in reponse", response.eval_count)
print("Words in answer", len(response.message.content.split()))
print("Tokens per word for answer", response.eval_count / len(response.message.content.split()))