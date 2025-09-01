from langchain_google_genai import GoogleGenerativeAIEmbeddings
from db_melvus import search_embeddings
from db_postgrace import get_messages_by_ids_ordered
import os
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer

load_dotenv()

class SemanticSearch:
    def __init__(self):
        print("Initializing SentenceTransformer embedding model...")
        self.embeddings = SentenceTransformer('all-MiniLM-L6-v2')
        print("SentenceTransformer configured successfully!")
    
    def get_embedding(self, text):
        return self.embeddings.encode(text)
    
    def search(self, query_text, top_k=5, min_score=0.3, source="excel"):
        query_embedding = self.get_embedding(query_text)
        print(f"🔍 Searching for: '{query_text}'")
        
        # Search in appropriate collection
        collection_name = "message_embeddings_384" if source == "excel" else "message_embeddings"
        milvus_results = search_embeddings(query_embedding, top_k=top_k * 2, collection_name=collection_name)
        
        if not milvus_results:
            print("No results found")
            return []
            
        # Filter by minimum score
        filtered_results = [r for r in milvus_results if r['score'] >= min_score]
        print(f"Found {len(filtered_results)} results above score threshold {min_score}")
        
        if not filtered_results:
            print("No results meet minimum score threshold")
            return []
            
        filtered_results = filtered_results[:top_k]
        
        if source == "excel":
            # For Excel data, message_id is the ticket number from Excel
            return self._format_excel_results(filtered_results)
        else:
            # For database data, get full message details from PostgreSQL
            return self._format_database_results(filtered_results)
    
    def _format_excel_results(self, milvus_results):
        import pandas as pd
        excel_file = "Ticket_Data_2025_08_27.xlsx"
        try:
            df = pd.read_excel(excel_file)
        except Exception as e:
            print(f"Error reading Excel file for message lookup: {e}")
            df = None
        results = []
        for result in milvus_results:
            ticket_no = result['message_id']
            message = ''
            if df is not None:
                row = df.loc[df['TicketNo'] == int(ticket_no)] if ticket_no.isdigit() else df.loc[df['TicketNo'] == ticket_no]
                if not row.empty:
                    message = str(row.iloc[0].get('ForwardMessage', ''))
            results.append({
                'ticket_no': ticket_no,
                'similarity_score': result['score'],
                'message': message
            })
        return results
    
    def _format_database_results(self, milvus_results):
        """Format results from database-based embeddings"""
        message_ids = [r['message_id'] for r in milvus_results]
        full_messages = get_messages_by_ids_ordered(message_ids)
        
        results = []
        score_map = {r['message_id']: r['score'] for r in milvus_results}
        
        for msg in full_messages:
            results.append({
                'message_id': msg['id'],
                'ticket_id': msg['ticket_id'],
                'message': msg['message'],
                'created_by': msg['created_by'],
                'created_date': msg['created_date'],
                'similarity_score': score_map.get(msg['id'], 0.0),
                'source': 'database'
            })
        
        return results
    
    def search_excel_tickets(self, query_text, top_k=5, min_score=0.3):
        """Search specifically in Excel-based ticket data"""
        return self.search(query_text, top_k, min_score, source="excel")
    
    def search_database_messages(self, query_text, top_k=5, min_score=0.3):
        """Search specifically in database message data"""
        return self.search(query_text, top_k, min_score, source="database")
    
    def search_in_ticket(self, query_text, ticket_id, top_k=3):
        """Search within a specific ticket (database only)"""
        all_results = self.search_database_messages(query_text, top_k=50) 
        ticket_results = [r for r in all_results if r['ticket_id'] == ticket_id]
        return ticket_results[:top_k]