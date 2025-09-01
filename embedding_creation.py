from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from db_melvus import insert_embeddings
from xl_data_read import read_excel_in_batches
from text_cleaning import clean_text

load_dotenv()

excel_file = "Ticket_Data_2025_08_27.xlsx"

embeddings_model = SentenceTransformer('all-MiniLM-L6-v2')


total_processed = 0
for batch in read_excel_in_batches(excel_file, desired_rows=1000, batch_size=100):
    message_ids = [row[0] for row in batch]
    message_texts = [clean_text(row[1]) for row in batch]
    message_embeddings = embeddings_model.encode(message_texts, show_progress_bar=False)
    
    data = [
        {"message_id": str(message_id), "vector": embedding}
        for message_id, embedding in zip(message_ids, message_embeddings)
    ]

    result = insert_embeddings(data, collection_name="message_embeddings_384")
    if result:
        print(f"✅ Batch inserted successfully: {len(data)} embeddings")
        total_processed += len(data)
    else:
        print("❌ Failed to insert batch")
        break
print(f"🎉 Completed! Total processed: {total_processed} embeddings")
