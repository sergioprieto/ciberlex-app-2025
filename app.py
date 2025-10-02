from flask import Flask, request, jsonify
from pinecone_client import PineconeClient
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Initialize OpenAI and Pinecone clients
openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
pinecone_client = PineconeClient()

@app.route("/")
def hello():
    return "Ciberlex Teams Bot Emulator - Local Testing Environment"

@app.route("/api/messages", methods=["POST"])
def messages():
    try:
        data = request.json
        user_message = data.get('text', '')

        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        # Generate RAG response
        response = generate_response(user_message)

        return jsonify({
            "type": "message",
            "text": response
        })
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

def generate_response(query: str):
    """Generate response using RAG pipeline"""
    try:
        # Step 1: Get relevant documents from Pinecone
        relevant_docs = query_pinecone(query)

        # Step 2: Prepare context from retrieved documents
        context = prepare_context(relevant_docs)

        # Step 3: Generate response using OpenAI with context
        response = generate_openai_response(query, context)

        return response
    except Exception as e:
        return f"Error generating response: {str(e)}"

def query_pinecone(query: str):
    """Query Pinecone for relevant documents"""
    # Using text-embedding-3-small for better performance and cost
    query_embedding = openai_client.embeddings.create(
        input=[query],
        model="text-embedding-3-small"
    ).data[0].embedding

    results = pinecone_client.query_vector(query_embedding, top_k=10)
    return results

def prepare_context(relevant_docs):
    """Prepare context from Pinecone results"""
    context = ""
    for doc in relevant_docs.get('matches', []):
        metadata = doc.get('metadata', {})
        filename = metadata.get('filename', 'Unknown file')
        chunk_index = metadata.get('chunk_index', 'Unknown chunk')
        text = metadata.get('text', 'No text available')
        context += f"\n\nDocument: {filename}\n"
        context += f"Chunk {chunk_index}:\n"
        context += f"{text}\n"
    return context

def generate_openai_response(query: str, context: str):
    """Generate response using OpenAI GPT-4o"""
    prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"

    response = openai_client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "system",
                "content": "Eres un especialista en educación y tienes a disposición unos sílabos sobre unos cursos técnicos. Debes apoyar al usuario de la mejor manera posible respondiendo a sus preguntas."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7,
        max_tokens=1500
    )

    return response.choices[0].message.content

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3978, debug=True)
