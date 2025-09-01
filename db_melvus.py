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

def insert_embeddings(data, collection_name="message_embeddings_384"):
    client = get_client()
    res = client.insert(
        collection_name=collection_name,
        data=data)
    return res

def check_collection_schema(collection_name="message_embeddings_384"):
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

def search_embeddings(query_embedding, top_k=5, collection_name="message_embeddings_384"):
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

def delete_all_entries(collection_name="message_embeddings_384"):
    client = get_client()
    try:
        res = client.delete(
            collection_name=collection_name,
            filter="message_id != ''"
        )
        print(f"All entries deleted from collection '{collection_name}'.")
        return res
    except Exception as e:
        print(f"Error deleting entries: {e}")
        return None