import os 
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from db_melvus import insert_embeddings
from db_postgrace import get_all_messages_for_embedding

load_dotenv()

google_api_key=os.getenv('GOOGLE_API_KEY')

embeddings_model = GoogleGenerativeAIEmbeddings(model="gemini-embedding-001", google_api_key=google_api_key)


for batch in get_all_messages_for_embedding(batch_size=50):
    message_ids = [row[0] for row in batch]
    message_texts = [row[1] for row in batch]
    message_embeddings = embeddings_model.embed_documents(message_texts)
    
    data = [
        {"message_id": message_id, "vector": embedding}
        for message_id, embedding in zip(message_ids, message_embeddings)
    ]
    print(insert_embeddings(data))

