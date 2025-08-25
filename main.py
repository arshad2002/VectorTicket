from semantic_search import SemanticSearch

def search():
    print("Initializing Semantic Search...")
    search_engine = SemanticSearch()


    while True:
        query = input("Enter your search query (or 'exit' to quit): ")
        if query.lower() == 'exit':
            break

        results = search_engine.search(query, top_k=3, min_score=0.1)
        
        if results:
            print(f"✅ Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"  {i}. Ticket #{result['ticket_id']} - Score: {result['similarity_score']:.3f}")
                print(f"     {result['message'][:80]}...")
        else:
            print("No results found")
    


if __name__ == "__main__":
    search()
