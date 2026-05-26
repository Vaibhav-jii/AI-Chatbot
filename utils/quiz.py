from langchain_ollama import OllamaLLM


def generate_quiz(text):
    llm = OllamaLLM(model="llama3")
    prompt = f"""
    Generate 5 MCQ questions with 4 options each and correct answers from the following content:

    {text}

    Format each question like this:
    Q1. Question here?
    A) option
    B) option
    C) option
    D) option
    Answer: A
    """
    return llm.invoke(prompt)