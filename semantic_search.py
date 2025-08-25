from langchain_google_genai import GoogleGenerativeAIEmbeddings
from db_melvus import search_embeddings
from db_postgrace import get_messages_by_ids_ordered
import os
from dotenv import load_dotenv

load_dotenv()

class SemanticSearch:
    def __init__(self):
        print("Initializing Gemini embedding model via LangChain...")
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        print("Gemini configured successfully!")
    
    def get_embedding(self, text):
        return self.embeddings.embed_query(text)
    
    def search(self, query_text, top_k=5, min_score=0.3):
        query_embedding = self.get_embedding(query_text)
        # print(f"Generated query embedding with {len(query_embedding)} dimensions")
        milvus_results = search_embeddings(query_embedding, top_k=top_k * 2, collection_name="message_embeddings")
        # print(f"Found {len(milvus_results)} results from Milvus")
        
        if not milvus_results:
            print("No results found")
            return []
        filtered_results = [r for r in milvus_results if r['score'] >= min_score]
        # print(f"After filtering (min_score={min_score}): {len(filtered_results)} results")
        
        if not filtered_results:
            print("No results meet minimum score threshold")
            return []
        filtered_results = filtered_results[:top_k]

        message_ids = [r['message_id'] for r in filtered_results]
        full_messages = get_messages_by_ids_ordered(message_ids)
        results = []
        score_map = {r['message_id']: r['score'] for r in filtered_results}
        
        for msg in full_messages:
            results.append({
                'message_id': msg['id'],
                'ticket_id': msg['ticket_id'],
                'message': msg['message'],
                'created_by': msg['created_by'],
                'created_date': msg['created_date'],
                'similarity_score': score_map.get(msg['id'], 0.0)
            })
        
        return results
    
    def search_in_ticket(self, query_text, ticket_id, top_k=3):

        all_results = self.search(query_text, top_k=50) 
        ticket_results = [r for r in all_results if r['ticket_id'] == ticket_id]
        return ticket_results[:top_k]
    