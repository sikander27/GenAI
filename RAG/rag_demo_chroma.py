import os
import sys

# To run this script, you must use Python 3 and install chromadb:
# 1. python3 -m venv venv
# 2. source venv/bin/activate
# 3. pip install chromadb
# 4. python rag_demo_chroma.py

try:
    import chromadb
except ImportError:
    print("Error: chromadb is not installed. Please install it using 'pip install chromadb' in a Python 3 environment.")
    sys.exit(1)

def main():
    print("=== Semantic Candidate Search: Basic RAG Demo ===\n")
    
    # 1. Initialize ChromaDB (In-Memory for simplicity)
    # This runs entirely locally and doesn't require Docker or external databases.
    print("Initializing local ChromaDB vector database...")
    chroma_client = chromadb.Client()
    
    # Create a vector collection called "candidates"
    # By default, ChromaDB uses the local 'all-MiniLM-L6-v2' model to generate embeddings 
    # automatically, so we don't need an OpenAI API key or network request for embedding!
    collection = chroma_client.create_collection(name="candidates")
    
    # 2. Define Dummy Data
    print("Loading dummy candidates into the vector DB...\n")
    dummy_candidates = [
        {
            "id": "can_1",
            "name": "Alice Johnson",
            "text": "Seasoned Backend Developer with 6 years of experience. Expert in Python, Django, and PostgreSQL. Has successfully led a team of 4 to architect microservices on AWS, improving system latency by 30%."
        },
        {
            "id": "can_2",
            "name": "Bob Smith",
            "text": "Creative Frontend Engineer focused on React and Vue.js. 3 years experience building interactive UI/UX for e-commerce platforms. Deep understanding of CSS, Tailwind, and responsive design."
        },
        {
            "id": "can_3",
            "name": "Charlie Davis",
            "text": "Data Scientist specializing in Machine Learning and NLP. Proficient in Python, pandas, scikit-learn, and TensorFlow. Built a recommendation engine that boosted sales by 15%."
        },
        {
            "id": "can_4",
            "name": "Diana Ross",
            "text": "Full Stack Developer with a background in Node.js and Angular. 4 years of experience. Skilled at API design, MongoDB, and CI/CD pipelines using GitHub Actions."
        },
        {
            "id": "can_5",
            "name": "Evan Wright",
            "text": "Junior Python Developer with 1 year experience. Familiar with Flask and basic SQL. Good team player, eager to learn, and has contributed to several open-source Python libraries."
        }
    ]
    
    # 3. Ingestion (Embedding & Storage)
    # We pass the raw text to Chroma, and it embeds and stores it for us implicitly.
    collection.add(
        ids=[c["id"] for c in dummy_candidates],
        documents=[c["text"] for c in dummy_candidates],
        metadatas=[{"name": c["name"]} for c in dummy_candidates]
    )
    
    # 4. Search Query Definition
    query = "I need a backend developer who has led a team and understands microservices."
    print(f"Employer Search Query: '{query}'\n")
    
    # 5. Retrieval (Semantic Matching)
    print("Performing semantic searches in Vector DB...\n")
    results = collection.query(
        query_texts=[query],
        n_results=2 # Retrieve top 2 matches
    )
    
    # Print the raw retrieved matches
    print("====== TOP MATCHES FOUND ======")
    retrieved_context = ""
    for idx, (doc, meta, distance) in enumerate(zip(results['documents'][0], results['metadatas'][0], results['distances'][0])):
        print(f"Rank {idx+1}: {meta['name']}")
        print(f"Profile: {doc}")
        print(f"Similarity Score (Lower is closer): {distance:.4f}\n")
        
        retrieved_context += f"Candidate Name: {meta['name']}\nProfile Summary: {doc}\n\n"
        
    print("===============================\n")
    
    # 6. LLM Generation prep
    # Since we do not have an API key right now, we print a prompt you can manually
    # copy/paste to ChatGPT, Claude, or a local models.
    
    print("====== RAG LLM GENERATION STEP ======")
    print("Since we don't have an OpenAI API key, copy and paste the text between the dashed lines below into ChatGPT/Claude:\n")
    
    llm_prompt = f"""You are an expert technical recruiter assistant. An employer has searched for the following query:
"{query}"

I have searched my database and found the following top candidate matches:
{retrieved_context}

Based ONLY on the candidate matches provided above, write a short summary explaining to the employer why the top candidate is a good match for their specific query. Be concise and professional.
"""
    
    print("-" * 50)
    print(llm_prompt)
    print("-" * 50)
    print("\nEnd of RAG Demo.")

if __name__ == "__main__":
    main()

