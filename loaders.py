from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

def load_and_split_docs(file_path: str, chunk_size=1000, chunk_overlap=100):
    """
    Loads a text file, splits it into smaller chunks, and returns a list of documents.
    """
    if file_path is None:
        raise ValueError("file_path cannot be None")
    elif file_path.endswith('.pdf'):
        loader = PyPDFLoader(file_path)
    else:
        loader = TextLoader(file_path)
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    split_docs = text_splitter.split_documents(docs)

    return split_docs


def create_vector_store(docs):
    """
    Creates embeddings and stores them in a Chroma vector store. 
    Returns the vector store instance.
    """
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = Chroma.from_documents(docs, embedding=embeddings)
    return vector_store
