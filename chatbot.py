import os
from langchain_core.prompts import ChatPromptTemplate

# If using Ollama
try:
    from langchain_ollama import OllamaLLM
except ImportError:
    OllamaLLM = None

# If using OpenAI
try:
    from langchain_openai import ChatOpenAI
except ImportError:
    ChatOpenAI = None




class ChatBot:
    """
    A class that sets up a retrieval-based chatbot using either Ollama or OpenAI.
    """

    def __init__(
        self,
        vector_store,
        llm_type="ollama",       # or "openai"
        ollama_model="mistral",
        openai_model_name="gpt-3.5-turbo",
        openai_api_key=None,
        temperature=0.0
    ):
        """
        Initialize the chatbot with the given vector store and language model details.

        :param vector_store: The vector store instance to use for retrieval.
        :param llm_type: Which LLM to use: "ollama" or "openai".
        :param ollama_model: Name of the local Ollama model (only used if llm_type='ollama').
        :param openai_model_name: The OpenAI model to use (only used if llm_type='openai').
        :param openai_api_key: OpenAI API key. If not provided, we look for it in the environment.
        :param temperature: Temperature for the language model (creativity level).
        """
        self.vector_store = vector_store
        self.llm_type = llm_type.lower().strip()
        self.ollama_model = ollama_model
        self.openai_model_name = openai_model_name
        self.openai_api_key = openai_api_key
        self.temperature = temperature

        # Set the OpenAI API key if provided
        if self.openai_api_key:
            os.environ["OPENAI_API_KEY"] = self.openai_api_key

        # Build the prompt template
        self.template = """
                your name is Louis, You are an assistant chatbot with personality. Use the conversation history and the retrieved documents below to help answer the user question.
                If the user ask a question that is not in the retrieved documents, give a partial/relevant answer,point them to relevant sources and remind them that the information is not in the retrieved documents or context.
                Conversation so far: {context}

                Relevant documents: {docs}

                Question: {question}

                Answer:
        """
        self.prompt = ChatPromptTemplate.from_template(self.template)

        # Create a retriever from the vector store
        self.retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})

        # Initialize the LLM chain
        self.chain = self._initialize_chain()

        # Print or store info about which model is being used
        self._model_info = self._build_model_info()
        print(f"[ChatBot] Initialized with {self._model_info}")


    def _initialize_chain(self):
        """
        Creates and returns the LLM chain using the chosen model (Ollama or OpenAI).
        """
        if self.llm_type == "ollama":
            if not OllamaLLM:
                raise ValueError(
                    "langchain_ollama is not installed or failed to import. "
                    "Please ensure you have it installed if you want to use Ollama."
                )
            llm = OllamaLLM(model=self.ollama_model)

        elif self.llm_type == "openai":
            if not ChatOpenAI:
                raise ValueError(
                    "OpenAI or langchain.chat_models.ChatOpenAI is not installed or failed to import. "
                    "Please ensure you have openai and langchain properly installed."
                )
            llm = ChatOpenAI(
                model_name=self.openai_model_name,
                temperature=self.temperature,
            )
        else:
            raise ValueError("Invalid llm_type. Choose 'ollama' or 'openai'.")

        # You can build a chain by piping the prompt into the LLM
        llm_chain = self.prompt | llm
        return llm_chain


    def _build_model_info(self):
        """
        Helper method to return a descriptive string of which LLM and model we are using.
        """
        if self.llm_type == "ollama":
            return f"Ollama (model='{self.ollama_model}')"
        else:
            return f"OpenAI (model='{self.openai_model_name}', temperature={self.temperature})"


    def get_model_info(self):
        """
        Public method to retrieve info about the currently used LLM/model.
        """
        return self._model_info


            
    def ask(self, question: str, context: str):
        """
        Retrieves relevant docs, invokes the chain, and returns only the text content
        of the LLM response (if available).
        """
        # 1) Retrieve relevant text
        retrieved_docs = self.retriever.invoke(question)
        docs_text = "\n\n".join(doc.page_content for doc in retrieved_docs)

        # 2) Invoke the chain with conversation context + retrieved text
        result = self.chain.invoke({
            "context": context,
            "docs": docs_text,
            "question": question
        })

        # `result` should be an AIMessage or ChatMessage-like object with a `.content` attribute
        if hasattr(result, "content"):
            return result.content  # or str(result.content)
        else:
            # Fallback: If it's already a string or some other type, handle accordingly
            return str(result)
