import ollama
from time import perf_counter

MODEL = "llama3.2"
SMALL_MODEL = "llama3.2:1b"

query = "Explain what a large language model is in two sentences."
response = ollama.chat(model=MODEL, messages=[{
    "role": "user", 
    "content": query}])

print(response.message.content)
print("Tokens in prompt", response.prompt_eval_count)
print("Tokens in reponse", response.eval_count)
print("Words in answer", len(response.message.content.split()))
print("Tokens per word for answer", response.eval_count / len(response.message.content.split()))

def ask(prompt, temperature=0.7, model=MODEL):
    response = ollama.chat(model=model, 
                           options={"temperature": temperature},
                           messages=[{
                               "role": "user", 
                               "content": prompt,
                               }])
    return response.message.content

print(ask("Can you greet me in three languages?"))

temperatures = [0, 1.5]
repeats = 3
for temperature in temperatures:
    for _ in range(repeats):
        response = ask("Suggest one name for a new bike shop. Answer with the name only.", 
                       temperature=temperature)
        print("For temperature", temperature, "the response is", response)

print(ask("My name is Alex."))
print(ask("What is my name?"))

print(ask("What is the newest version of Python you know about?"))
print(ask("What happened in the news yesterday?"))

print(ask("How many times does the letter r appear in the word strawberry?"))
print(ask("How many times does the letter r appear in the word straw?"))
print(ask("How many times does the letter r appear in the word berry?"))
print(ask("How many times does the letter r appear in the word straw? \
          How many times does the letter r appear in the word berry? \
          How many times does the letter r appear in the word strawberry?"))
print("Actual count:", "strawberry".count("r"))

questions = ["Could you give me a recipe for chocolate chip cookies?",
             "Translate the first paragraph of the French edition of 'Les Misérables' by Victor Hugo into English.",
             "Tell me everything you know about ancient Greek pottery"]
models = [MODEL, SMALL_MODEL]
for question in questions:
    for model in models:
        start = perf_counter()
        response = ask(question, model=model)
        end = perf_counter()
        print(response)
        print(f"Time: {(end - start):.1f} seconds")

# Written answers
# Exercise 5: repeating the same question with different temperatures
# Increasing the temperature increases the variation in the responses.

# Exercise 6: remembering between calls
# The model does not remember information between calls, so that is why the name is not remembered.

# Exercise 7: knowledge cutoff
# The knowledge cutoff answers are due to the model not having access to information that is not in its training data. 
# The model does, at least sometimes, add to its response that it cannot provide answers beyond its knowledge cutoff. 

# Exercise 8: counting letters
# The model might get counting the letter "r" in the word "strawberry" wrong 
# because it works in tokens, which are pieces of words, rather than letters.

# Exercise 9: how a chatbot writes its answer, explained for a friend who does not code
# The technology behind a chatbot is a large language model.
# It splits the words in a text into chunks called tokens to be able to process them.
# A large language model creates its answer by predicting the next token in a sentence. 
# This next token prediction ability is gained during training, where the model learns 
# to predict the next token from large amounts of training data.
# The temperature determines how the model picks the next token: 
# a lower temperature means to more often pick from the next tokens with the highest probabilites,
# a higher temperature means to more often pick token options with lower probabilites.

# Exercise 10: model size comparison
# The larger model takes longer time than the smaller model, but it usually gives more elaborate responses with fewer errors.
# Question 1: Both models generate a realistic cookie recipe.
# Question 2: Neither model has identified the first paragraph correctly yet. The model either says that it is unable to provide the first paragraph, 
# or gives a paragraph that is not the first. The translation part seems to work well, even if the paragraph is not the correct one.
# Question 3: Both models give elaborate summaries of ancient Greek pottery.