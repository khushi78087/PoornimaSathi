import os
from langchain_community.document_loaders import TextLoader, DirectoryLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS

# 1. Set your API Key
os.environ["GOOGLE_API_KEY"] = "AIzaSyBxPJunrtgEYUwnPhkM1DszWyWB3Xio7uE"
def create_vector_db():
    # 2. Point to your new 'docs' folder and look for .txt files
    # We change PyPDFLoader to TextLoader
    loader = DirectoryLoader('docs/', glob="*.txt", loader_cls=TextLoader , loader_kwargs={'encoding': 'utf-8'})
    
    try:
        documents = loader.load()
        print(f"Loaded {len(documents)} documents.")
    except Exception as e:
        print(f"Error loading documents: {e}")
        return

    # 3. Split the text into readable chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    texts = text_splitter.split_documents(documents)

    # 4. Create the search index (The "Brain")
   # In ingest.py, change this line:
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")    
    vector_db = FAISS.from_documents(texts, embeddings)
    vector_db.save_local("faiss_index")
    print("Successfully created the university knowledge base!")

if __name__ == "__main__":
    create_vector_db()