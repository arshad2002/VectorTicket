# Semantic Search with PostgreSQL and Milvus

A semantic search system that stores ticket messages in PostgreSQL and uses Milvus vector database for fast similarity search with Gemini embeddings.

## Architecture

- **PostgreSQL**: Stores original ticket messages and metadata
- **Milvus**: Stores 3072-dimensional Gemini embeddings for vector similarity search
- **LangChain + Gemini**: Generates consistent embeddings for documents and queries
- **Python**: Orchestrates the entire system

## Prerequisites

- Python 3.8+
- PostgreSQL database
- Milvus vector database (local or cloud)
- Google API key for Gemini embeddings
- UV package manager

## Installation

1. **Clone/Download the project**
   ```bash
   cd "Semantic search"
   ```

2. **Install dependencies using UV**
   ```bash
   uv sync
   ```

## Environment Setup

Create a `.env` file in the project root with the following variables:

```env
# Google API Key for Gemini Embeddings
GOOGLE_API_KEY=your_google_api_key_here

# Milvus Vector Database Configuration
MILVUS_URL=your_milvus_url_here
MILVUS_USER_NAME=your_milvus_username
MILVUS_PASSWORD=your_milvus_password
MILVUS_TOKEN=your_milvus_token

# PostgreSQL Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=practice
DB_USER=postgres
DB_PASSWORD=admin
```

### Getting API Keys and Services

#### 1. Google API Key (Gemini)
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key to `GOOGLE_API_KEY` in your `.env` file

#### 2. Milvus Database
**Option A: Milvus Cloud (Recommended)**
1. Sign up at [Milvus Cloud](https://cloud.zilliz.com/)
2. Create a cluster
3. Get connection details and add to `.env`

**Option B: Local Milvus**
```bash
# Using Docker Compose
docker-compose up -d
# Or follow: https://milvus.io/docs/install_standalone-docker.md
```

#### 3. PostgreSQL Database
1. Install PostgreSQL locally or use a cloud service
2. Create a database named `practice`
3. Update connection details in `.env`

## Database Setup

### 1. Create PostgreSQL Table
```sql
CREATE TABLE ticket_messages (
    id SERIAL PRIMARY KEY,
    ticket_id INT NOT NULL,
    message VARCHAR(500) NOT NULL,
    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(100) DEFAULT 'System'
);

-- Insert sample data (or use your own)
-- See the SQL file for 100+ sample records
```

### 2. Create Milvus Collection
The collection will be created automatically when you run the embedding creation script.

## Usage

### 1. Generate and Store Embeddings
**IMPORTANT: Run this first to populate the vector database**

```bash
uv run embedding_creation.py
```

This will:
- Read all messages from PostgreSQL
- Generate Gemini embeddings (3072 dimensions)
- Store embeddings in Milvus with message_id references

### 2. Run Semantic Search
```bash
uv run main.py
```

Or for testing:
```bash
uv run test_search.py
```

### 3. Interactive Search
```python
from semantic_search import SemanticSearch

# Initialize search engine
search = SemanticSearch()

# Search for tickets
results = search.search("login problems", top_k=5, min_score=0.3)

# Print results
search.print_results(results, "login problems")

# Search within specific ticket
ticket_results = search.search_in_ticket("error message", ticket_id=1001, top_k=3)
```

## Project Structure

```
semantic-search/
├── .env                    # Environment variables (create this)
├── README.md              # This file
├── pyproject.toml         # UV dependencies
├── uv.lock               # UV lock file
├── main.py               # Main application entry point
├── embedding_creation.py  # Script to generate and store embeddings
├── test_search.py        # Test script for search functionality
├── semantic_search.py    # Main search class
├── db_postgrace.py       # PostgreSQL database functions
├── db_melvus.py          # Milvus vector database functions
└── setup_collection.py   # Collection setup utilities
```

## API Reference

### SemanticSearch Class

```python
class SemanticSearch:
    def __init__(self):
        """Initialize with Gemini embedding model"""
        
    def search(self, query_text, top_k=5, min_score=0.3):
        """
        Perform semantic search
        Args:
            query_text (str): Search query
            top_k (int): Number of results to return
            min_score (float): Minimum similarity score (0-1)
        Returns:
            list: Search results with full message data
        """
        
    def search_in_ticket(self, query_text, ticket_id, top_k=3):
        """Search within a specific ticket"""
        
    def print_results(self, results, query_text=""):
        """Pretty print search results"""
```

## Example Searches

```python
# Technical issues
search.search("database connection timeout")
search.search("login page not loading")
search.search("email notifications failing")

# User problems
search.search("cannot access account")
search.search("payment processing error")
search.search("mobile app crashes")

# Performance issues
search.search("slow response time")
search.search("server overload")
```

## Troubleshooting

### Common Issues

1. **Dimension Mismatch Error**
   - Ensure you're using `gemini-embedding-001` model consistently
   - Recreate embeddings if you changed models

2. **Connection Errors**
   - Check `.env` file configuration
   - Verify database/Milvus service is running
   - Test connections individually

3. **No Search Results**
   - Ensure embeddings were created successfully
   - Lower the `min_score` parameter
   - Check if data exists in both databases

### Checking System Status

```python
# Check PostgreSQL connection
from db_postgrace import get_messages_count
print(f"Messages in PostgreSQL: {get_messages_count()}")

# Check Milvus collection
from db_melvus import check_collection_schema
check_collection_schema()
```

## Performance Notes

- **PostgreSQL**: Uses primary key indexes for fast message retrieval
- **Milvus**: Uses HNSW index for fast vector similarity search
- **Batch Processing**: Processes embeddings in configurable batches
- **Memory Efficient**: Streams data for large datasets

## Development

### Adding New Features

1. **Custom Embedding Models**: Modify `semantic_search.py`
2. **Additional Metadata**: Update PostgreSQL schema
3. **Different Vector Databases**: Create new `db_*.py` modules
4. **API Endpoints**: Add Flask/FastAPI wrapper

### Testing

```bash
# Test database connections
uv run -c "from db_postgrace import get_messages_count; print(get_messages_count())"

# Test search functionality
uv run test_search.py

# Test individual components
uv run -c "from semantic_search import SemanticSearch; s = SemanticSearch(); print('OK')"
```

## License

MIT License - feel free to use in your projects.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify environment configuration
3. Test individual components
4. Check logs for specific error messages
