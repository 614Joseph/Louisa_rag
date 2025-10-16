# 🤖 Louis - AI Chatbot with RAG

A sophisticated Retrieval-Augmented Generation (RAG) chatbot built with LangChain, featuring both command-line and web interfaces. Louis can answer questions about uploaded documents using either local Ollama models or OpenAI's API.

## ✨ Features

### 🌐 Web Interface (Chainlit)
- **Modern UI** with file upload via drag-and-drop
- **Dynamic model selection** - switch between Ollama and OpenAI models
- **Real-time chat** with conversation history
- **Settings panel** for easy configuration

### 📄 Document Processing
- **Text documents** (.txt files)
- **PDF documents** with text extraction

### 🤖 LLM Support
- **Ollama models**: mistral, llama3.2, llama2, codellama, phi
- **OpenAI models**: gpt-4o, gpt-4-turbo, gpt-4, gpt-3.5-turbo
- **Dynamic switching** between providers

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Ollama (for local models) or OpenAI API key
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd my_chatbot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv rlenv
   source rlenv/bin/activate  # On Windows: rlenv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables** (optional)
   ```bash
   # Create .env file
   echo "OPENAI_API_KEY=your_api_key_here" > .env
   ```

### Running the Application

#### 🌐 Web Interface (Recommended)
```bash
# Start the Chainlit web app
./run_chainlit.sh
# or manually:
source rlenv/bin/activate
chainlit run app.py --host 0.0.0.0 --port 5080
```

Then open http://localhost:5080 in your browser.

#### 💻 Command Line Interface
```bash
# Basic usage with Ollama
python main.py

# With specific model
python main.py --llm_type ollama --ollama_model llama3.2

# With OpenAI
python main.py --llm_type openai --openai_model_name gpt-4o
```

## 📁 Project Structure

```
my_chatbot/
├── app.py                 # 🌐 Chainlit web interface
├── main.py               # 💻 Command-line interface
├── chatbot.py            # 🤖 Core chatbot logic
├── loaders.py            # 📄 Document loading utilities
├── requirements.txt      # 📦 Dependencies
├── run_chainlit.sh      # 🚀 Quick start script
├── README.MD            # 📖 This file
└── text_for_llm.txt     # 📝 Default document
```

## ⚙️ Configuration

### Web Interface Settings
1. **LLM Provider**: Choose between Ollama or OpenAI
2. **Model**: Select specific model (auto-updates based on provider)
3. **OpenAI API Key**: Required if using OpenAI

### Command Line Options
```bash
python main.py --help
```

## 🔧 Development

### Adding New Models
1. **Ollama**: Download with `ollama pull <model-name>`
2. **OpenAI**: Add to the model list in `app.py`

### Customizing the Chatbot
- Edit `chatbot.py` for prompt templates
- Modify `loaders.py` for document processing
- Update `app.py` for UI changes

## 📚 Dependencies

Key libraries used:
- **LangChain**: RAG framework
- **Chainlit**: Web UI
- **Ollama**: Local LLM integration
- **OpenAI**: Cloud LLM integration
- **ChromaDB**: Vector storage
- **HuggingFace**: Embeddings

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Built with [LangChain](https://langchain.com/)
- UI powered by [Chainlit](https://chainlit.io/)
- LLM support via [Ollama](https://ollama.ai/) and [OpenAI](https://openai.com/)

---

**Made with ❤️ for AI/ML enthusiasts**