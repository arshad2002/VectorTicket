import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()
dbname = os.getenv("DB_NAME")
user = os.getenv("DB_USER")
password = os.getenv("DB_PASSWORD")
host = os.getenv("DB_HOST", "localhost")
port = os.getenv("DB_PORT", "5432")

def get_db_connection():
    return psycopg2.connect(
        dbname=dbname,
        user=user,
        password=password,
        host=host,
        port=port
    )

def get_messages_count():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM ticket_messages")
                return cursor.fetchone()[0]
    except Exception as e:
        print(f"Error getting message count: {e}")
        return 0

def get_messages_batch(batch_size, offset=0):

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                query = """
                SELECT id, message 
                FROM ticket_messages 
                ORDER BY id
                LIMIT %s OFFSET %s
                """
                cursor.execute(query, (batch_size, offset))
                results = cursor.fetchall()
                return results
                
    except Exception as e:
        print(f"Error fetching message batch: {e}")
        return []

def get_all_messages_for_embedding(batch_size=50):
    """
    Generator function to process all messages in batches
    """
    total_count = get_messages_count()
    print(f"Total messages to process: {total_count}")
    
    if total_count == 0:
        print("No messages found!")
        return
    
    offset = 0
    batch_num = 1
    total_batches = (total_count + batch_size - 1) // batch_size
    
    while offset < total_count:
        batch = get_messages_batch(batch_size, offset)
        
        if not batch:
            break
            
        print(f"Processing batch {batch_num}/{total_batches}: {len(batch)} messages")
        yield batch
        
        offset += batch_size
        batch_num += 1
    
    print("All messages processed!")

def get_messages_by_ids(message_ids):
    """
    Get multiple messages by their primary key IDs (batch query)
    
    Args:
        message_ids (list): List of primary key IDs
        
    Returns:
        list: List of message dictionaries
    """
    if not message_ids:
        return []
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                # Create placeholders for IN clause
                placeholders = ','.join(['%s'] * len(message_ids))
                
                query = f"""
                SELECT id, ticket_id, message, created_date, created_by 
                FROM ticket_messages 
                WHERE id IN ({placeholders})
                ORDER BY id
                """
                
                cursor.execute(query, message_ids)
                results = cursor.fetchall()
                
                messages = []
                for result in results:
                    messages.append({
                        'id': result[0],
                        'ticket_id': result[1],
                        'message': result[2], 
                        'created_date': result[3],
                        'created_by': result[4]
                    })
                    
                return messages
                
    except Exception as e:
        print(f"Error fetching messages by IDs: {e}")
        return []

def get_messages_by_ids_ordered(message_ids):
    """
    Get multiple messages maintaining the order of input IDs
    (useful for semantic search results where order matters)
    
    Args:
        message_ids (list): List of primary key IDs in desired order
        
    Returns:
        list: List of message dictionaries in same order as input
    """
    if not message_ids:
        return []
    
    messages = get_messages_by_ids(message_ids)
    
    # Create a lookup dictionary
    message_dict = {msg['id']: msg for msg in messages}
    
    # Return in the original order, skip missing IDs
    ordered_messages = []
    for msg_id in message_ids:
        if msg_id in message_dict:
            ordered_messages.append(message_dict[msg_id])
    
    return ordered_messages
