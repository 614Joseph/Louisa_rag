import chainlit as cl
from loaders import load_and_split_docs, create_vector_store
from chatbot import ChatBot
import os
from dotenv import load_dotenv
import subprocess

# Load environment variables
load_dotenv()
os.environ["TOKENIZERS_PARALLELISM"] = "false"

def get_available_ollama_models():
    """Get list of downloaded Ollama models"""
    try:
        result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
        if result.returncode == 0:
            models = []
            for line in result.stdout.strip().split('\n')[1:]:  # Skip header
                if line.strip():
                    model_name = line.split()[0]  # Get first column (model name)
                    models.append(model_name)
            return models if models else ["mistral"]  # Fallback
        else:
            return ["mistral"]  # Fallback if ollama not working
    except:
        return ["mistral"]  # Fallback if ollama not installed

@cl.on_chat_start
async def start():
    """
    Initialize the chatbot when a user starts a chat session.
    """
    # Get available Ollama models
    ollama_models = get_available_ollama_models()
    openai_models = ["gpt-4o", "gpt-4-turbo", "gpt-4", "gpt-3.5-turbo"]
    
    # Set up chat settings
    settings = await cl.ChatSettings(
        [
            cl.input_widget.Select(
                id="LLMProvider",
                label="LLM Provider",
                values=["Ollama", "OpenAI"],
                initial_value="Ollama",
            ),
            cl.input_widget.Select(
                id="Model",
                label="Model",
                values=ollama_models + openai_models,  # Show all models
                initial_value=ollama_models[0] if ollama_models else "mistral",
            ),
            cl.input_widget.TextInput(
                id="OpenAIKey",
                label="OpenAI API Key",
                placeholder="sk-...",
            ),
        ]
    ).send()
    
    # Store settings in session
    cl.user_session.set("settings", {
        "LLMProvider": "Ollama",
        "Model": ollama_models[0] if ollama_models else "mistral",
        "OpenAIKey": "",
    })
    
    # Welcome message
    welcome_msg = f"""👋 Hi! I'm **Louis**, your AI assistant.

⚙️ **Configure your settings** in the panel on the left:
- Choose LLM provider
- Select model
- Add OpenAI API key (if using OpenAI)

📎 **Then attach a file** using the clip icon below!"""
    
    await cl.Message(content=welcome_msg).send()
    
    # Initialize with None - will be set when user uploads a file
    cl.user_session.set("chatbot", None)
    cl.user_session.set("context", "")


@cl.on_settings_update
async def setup_agent(settings):
    """
    Update settings when user changes them.
    """
    # If LLM provider changed, auto-select appropriate model
    if settings["LLMProvider"] == "Ollama":
        ollama_models = get_available_ollama_models()
        openai_models = ["gpt-4o", "gpt-4-turbo", "gpt-4", "gpt-3.5-turbo"]
        # If current model is OpenAI, switch to first Ollama model
        if settings["Model"] in openai_models:
            settings["Model"] = ollama_models[0] if ollama_models else "mistral"
    elif settings["LLMProvider"] == "OpenAI":
        ollama_models = get_available_ollama_models()
        openai_models = ["gpt-4o", "gpt-4-turbo", "gpt-4", "gpt-3.5-turbo"]
        # If current model is Ollama, switch to first OpenAI model
        if settings["Model"] in ollama_models:
            settings["Model"] = "gpt-4o"
    
    cl.user_session.set("settings", settings)
    
    # If chatbot already exists, notify user to re-upload file for changes to take effect
    chatbot = cl.user_session.get("chatbot")
    if chatbot is not None:
        await cl.Message(content="⚙️ Settings updated! Please re-upload your file.").send()


@cl.on_message
async def main(message: cl.Message):
    """
    Handle incoming messages from the user.
    """
    # Get current settings
    settings = cl.user_session.get("settings")
    
    # Check if files are attached
    if message.elements:
        # User attached a file - process it
        file = message.elements[0]  # Get first attached file
        
        msg = cl.Message(content=f"🔄 Processing **{file.name}**...")
        await msg.send()
        
        try:
            # Load documents and create vector store
            docs = load_and_split_docs(file.path)
            vector_store = create_vector_store(docs)
            
            # Determine LLM type and model
            llm_type = settings["LLMProvider"].lower()
            
            if llm_type == "openai" and not settings.get("OpenAIKey"):
                msg.content = "❌ Error: OpenAI API key required. Add it in settings."
                await msg.update()
                return
            
            # Initialize chatbot with selected settings
            chatbot = ChatBot(
                vector_store=vector_store,
                llm_type=llm_type,
                ollama_model=settings["Model"],
                openai_model_name=settings["Model"],
                openai_api_key=settings.get("OpenAIKey") or os.getenv("OPENAI_API_KEY"),
                temperature=0.0
            )
            
            # Store in session
            cl.user_session.set("chatbot", chatbot)
            cl.user_session.set("context", "")
            cl.user_session.set("filename", file.name)
            
            # Show success message
            msg.content = f"""✅ **{file.name}** processed!

🤖 **{settings['LLMProvider']}** ({settings['Model']})

💬 Ask me anything about it!"""
            await msg.update()
        except Exception as e:
            msg.content = f"❌ Error: {str(e)}"
            await msg.update()
        
        return
    
    # Get chatbot from session
    chatbot = cl.user_session.get("chatbot")
    
    # If no chatbot initialized yet, tell user to upload a file
    if chatbot is None:
        await cl.Message(content="⚠️ Please attach a file first using the 📎 clip icon!").send()
        return
    
    # Get context
    context = cl.user_session.get("context")
    
    # Create a response message
    response_msg = cl.Message(content="")
    await response_msg.send()
    
    # Get the answer from chatbot
    answer = chatbot.ask(message.content, context)
    
    # Update context
    context += f"You: {message.content}\nBot: {answer}\n"
    cl.user_session.set("context", context)
    
    # Update message with answer
    response_msg.content = answer
    await response_msg.update()
