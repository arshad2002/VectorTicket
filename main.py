from semantic_search import SemanticSearch

def display_result(i, result):
    if 'ticket_no' in result:
        print(f"  {i}. Ticket #{result['ticket_no']} - Score: {result['similarity_score']:.3f}")
        print(f"     Message: {result['message'][:80]}...")
    else:
        print(f"  {i}. Ticket #{result['ticket_id']} - Score: {result['similarity_score']:.3f}")
        print(f"     Message: {result['message'][:80]}...")
        print(f"     Source: Database")

def search():
    print("Initializing Semantic Search...")
    search_engine = SemanticSearch()

    while True:
        query = input("Enter your search query (or 'exit' to quit): ")
        query = query.lower()
        if query == 'exit':
            break

        results = search_engine.search_excel_tickets(query, top_k=5, min_score=0.3)
        
        if results:
            print(f"✅ Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                display_result(i, result)
        else:
            print("No results found")

if __name__ == "__main__":
    search()