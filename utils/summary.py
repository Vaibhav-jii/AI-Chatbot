from langchain_ollama import OllamaLLM

llm = OllamaLLM(model="llama3")

def generate_summary(text):
    prompt = f"""
    Summarize the following study material in concise bullet points:

    {text}
    """
    return llm.invoke(prompt)