from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_aws import ChatBedrockConverse
from dotenv import load_dotenv

load_dotenv()


MODEL_FACTORIES = {
    "openai" : lambda: ChatOpenAI(
        model="gpt-6-luna",
        max_tokens=800,
        timeout=30,
        max_retries=2,
    ),
    "groq": lambda: ChatGroq(
        model="openai/gpt-oss-120b",
        max_tokens=2000,
        timeout=30,
        max_retries=2,
    ),
    "google": lambda: ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        max_tokens=2000,
        timeout=30,
        max_retries=2,
    ),
    "bedrock": lambda: ChatBedrockConverse(
        model="amazon.nova-micro-v1:0",
        region_name="us-east-1",
        max_tokens=2000,
        temperature=0,
    ),
}


def llm_model(name: str):
    try:
        factory = MODEL_FACTORIES[name]
    except KeyError:
        raise ValueError(
            f"Unknown model: {name}. Choose from {list(MODEL_FACTORIES)}"
        ) from None
    return factory() 
    




# EXAMPLE
# result = llm_model.invoke({
#     "role": "user",
#     "content": "Explain LangChain."
# })

# result = llm_model.invoke([
#     HumanMessage(content="My name is Lokesh."),
#     AIMessage(content="Hello Lokesh!"),
#     HumanMessage(content="What is my name?")
# ])

# print(result.content)