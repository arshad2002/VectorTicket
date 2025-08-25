from pymilvus import MilvusClient
import os
from dotenv import load_dotenv

load_dotenv()

def get_client():
    return MilvusClient(
        uri=os.getenv("MILVUS_URL"),
        user=os.getenv("MILVUS_USER_NAME"),
        password=os.getenv("MILVUS_PASSWORD"),
        token=os.getenv("MILVUS_TOKEN")
    )

def create_collection_384d(collection_name="message_embeddings_384"):
    """
    Create a new collection with 384 dimensions for all-MiniLM-L6-v2 model
    """
    client = get_client()
    
    # Check if collection exists
    if client.has_collection(collection_name):
        print(f"Collection '{collection_name}' already exists")
        return collection_name
    
    # Create schema for 384-dimensional embeddings
    schema = {
        "fields": [
            {
                "field_name": "message_id",
                "datatype": "INT64",
                "is_primary": True,
                "auto_id": False
            },
            {
                "field_name": "vector",
                "datatype": "FLOAT_VECTOR",
                "dim": 384  # all-MiniLM-L6-v2 dimensions
            }
        ]
    }
    
    # Create collection
    client.create_collection(
        collection_name=collection_name,
        schema=schema
    )
    
    print(f"Collection '{collection_name}' created successfully with 384 dimensions")
    return collection_name

def insert_embeddings(data, collection_name="message_embeddings_384"):
    client = get_client()
    res = client.insert(
        collection_name=collection_name,
        data=data)
    return res

def check_collection_schema(collection_name="message_embeddings"):
    """Check the schema of the collection to see expected dimensions"""
    client = get_client()
    try:
        schema = client.describe_collection(collection_name)
        print(f"Collection '{collection_name}' schema:")
        print(schema)
        return schema
    except Exception as e:
        print(f"Error checking collection schema: {e}")
        return None

def search_embeddings(query_embedding, top_k=5, collection_name="message_embeddings"):
    client = get_client()
    results = client.search(
        collection_name=collection_name,
        data=[query_embedding],
        anns_field="vector",
        search_params={
            "metric_type": "COSINE",
            "params": {"nprobe": 10}
        },
        limit=top_k,
        output_fields=["message_id"]
    )
    hits = results[0]
    return [{"message_id": hit.entity.get("message_id"), "score": hit.score} for hit in hits]