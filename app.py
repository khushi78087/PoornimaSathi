import os
from flask import Flask, request, jsonify
from flask import render_template
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_classic.chains import RetrievalQA
from langchain_core.prompts import PromptTemplate


app = Flask(__name__)
os.environ["GOOGLE_API_KEY"] = "AIzaSyBxPJunrtgEYUwnPhkM1DszWyWB3Xio7uE"

# 1. Load the Brain using Google Embeddings
# In ingest.py, change this line:
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
db = FAISS.load_local("faiss_index", embeddings, allow_dangerous_deserialization=True)

# 2. Setup the Google AI (Gemini 1.5 Flash is the best free version)
# Change from 2.5-flash to 1.5-flash
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite" , mperature=0.3)

# 3. Setup the Chain
# This template tells the AI how to behave
template = """You are PoornimaSaathi. Answer briefly using the context.
Rules: Use **Bold** for names, * for lists, and include links if present.

Context: {context}
Question: {question}
Answer:"""

QA_CHAIN_PROMPT = PromptTemplate.from_template(template)

# Now, we update the chain to use this prompt
# This tells the AI to only look at the 2 most relevant pieces of info
# instead of trying to read the whole file, saving your "Resource" quota.
qa_chain = RetrievalQA.from_chain_type(
    llm=llm, 
    chain_type="stuff", 
    retriever=db.as_retriever(search_kwargs={"k": 1}), # Only fetch 2 chunks
    chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
)

@app.route("/")
def index_get():
    return render_template("base.html")

@app.post("/predict")
def predict():
    try:
        data = request.get_json()
        text = data.get("message")
        
        # This will tell us if Python is actually getting the message
        print(f"DEBUG: Processing message: {text}") 
        
        response = qa_chain.invoke({"query": text})
        result = response.get("result")
        
        # This will tell us if the AI actually answered
        print(f"DEBUG: AI Response: {result}") 
        
        return jsonify({"answer": result})

    except Exception as e:
        # THIS WILL PRINT THE ACTUAL ERROR TO YOUR TERMINAL
        print(f"!!! CRITICAL ERROR: {str(e)}") 
        return jsonify({"answer": "Technical Error: Check Terminal"})
    
if __name__ == "__main__":
    app.run(debug=True)