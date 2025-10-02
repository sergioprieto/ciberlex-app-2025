"""
Bot Framework handler for MS Teams Bot Emulator compatibility
"""
from botbuilder.core import TurnContext, ActivityHandler
from pinecone_client import PineconeClient
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
pinecone_client = PineconeClient()


class CiberlexBot(ActivityHandler):
    """Bot handler for Teams Bot Framework"""

    async def on_message_activity(self, turn_context: TurnContext):
        """Handle incoming message activities"""
        query = turn_context.activity.text
        response = await self.generate_response(query)
        await turn_context.send_activity(response)

    async def on_members_added_activity(self, members_added, turn_context: TurnContext):
        """Welcome message when members are added"""
        for member in members_added:
            if member.id != turn_context.activity.recipient.id:
                await turn_context.send_activity(
                    "¡Bienvenido a Ciberlex! "
                    "Soy tu asistente para consultas sobre cursos técnicos. "
                    "¿En qué puedo ayudarte?"
                )

    async def generate_response(self, query: str):
        """Generate RAG response"""
        try:
            # Step 1: Get relevant documents from Pinecone
            relevant_docs = self.query_pinecone(query)

            # Step 2: Prepare context from retrieved documents
            context = self.prepare_context(relevant_docs)

            # Step 3: Generate response using OpenAI with context
            response = self.generate_openai_response(query, context)

            return response
        except Exception as e:
            return f"Lo siento, ocurrió un error al procesar tu consulta: {str(e)}"

    def query_pinecone(self, query: str):
        """Query Pinecone for relevant documents"""
        # Using text-embedding-3-small for better performance
        query_embedding = openai_client.embeddings.create(
            input=[query],
            model="text-embedding-3-small"
        ).data[0].embedding

        results = pinecone_client.query_vector(query_embedding, top_k=10)
        return results

    def prepare_context(self, relevant_docs):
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

    def generate_openai_response(self, query: str, context: str):
        """Generate response using OpenAI GPT-4o"""
        prompt = f"Context:\n{context}\n\nQuestion: {query}\n\nAnswer:"

        response = openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Eres un especialista en educación y tienes a disposición "
                        "unos sílabos sobre unos cursos técnicos. "
                        "Debes apoyar al usuario de la mejor manera posible "
                        "respondiendo a sus preguntas."
                    )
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
