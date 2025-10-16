import argparse
import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"

# 1) Import the dotenv loader
from dotenv import load_dotenv

# 2) Call load_dotenv at startup
load_dotenv()

from loaders import load_and_split_docs, create_vector_store
from chatbot import ChatBot

def handle_conversation(chatbot: ChatBot):
    """
    Minimal chat loop using the ChatBot class.
    """
    context = ""
    print("Welcome to the chat bot. Type 'exit' to quit.\n")

    while True:
        question = input("You: ")
        if question.strip().lower() == "exit":
            break
        
        # Ask the chatbot
        answer = chatbot.ask(question, context)
        
        # Print the bot's response
        print(f"Bot: {answer}\n")
        
        # Append user & bot text to context
        context += f"You: {question}\nBot: {answer}\n"


def parse_arguments():
    """
    Parse command-line arguments to select between Ollama and OpenAI,
    plus other optional settings.
    """
    parser = argparse.ArgumentParser(description="Run a retrieval-based chatbot.")
    parser.add_argument(
        "--llm_type",
        type=str,
        default="ollama",
        choices=["ollama", "openai"],
        help="Which LLM to use: 'ollama' or 'openai'. Default is 'ollama'."
    )
    parser.add_argument(
        "--file_path",
        type=str,
        default="text_for_llm.txt",
        help="Path to the text file for building the knowledge base."
    )
    parser.add_argument(
        "--ollama_model",
        type=str,
        default="mistral",
        help="Local Ollama model name (only used if llm_type='ollama')."
    )
    parser.add_argument(
        "--openai_model_name",
        type=str,
        default="gpt-3.5-turbo",
        help="OpenAI model name (only used if llm_type='openai')."
    )
    parser.add_argument(
        "--openai_api_key",
        type=str,
        default=None,
        help="OpenAI API key (only used if llm_type='openai'). "
             "If not provided here, it will be taken from .env or environment."
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Temperature for the model (creativity level)."
    )
    return parser.parse_args()


if __name__ == '__main__':
    args = parse_arguments()
    
    # 3) If user did not supply --openai_api_key, we fall back to the .env or environment.
    openai_api_key = args.openai_api_key or os.getenv("OPENAI_API_KEY")

    # 4) Load and split the documents
    docs = load_and_split_docs(args.file_path)

    # 5) Create the vector store
    vector_store = create_vector_store(docs)

    # 6) Instantiate the chatbot with user-specified arguments
    chatbot = ChatBot(
        vector_store=vector_store,
        llm_type=args.llm_type,
        ollama_model=args.ollama_model,
        openai_model_name=args.openai_model_name,
        openai_api_key=openai_api_key,
        temperature=args.temperature
    )

    # 7) Start conversation
    handle_conversation(chatbot)
