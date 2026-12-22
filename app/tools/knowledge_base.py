"""ChromaDB knowledge-base setup and retrieval tools."""
import chromadb
from app.config import CHROMA_PATH

SEED_DOCS = [
    ("app500", "Application errors: HTTP 500", "application",
     "An HTTP 500 response means the server encountered an unexpected condition. Check application logs around the request timestamp, recent deployments, environment configuration, and upstream service availability. Capture a request ID. Do not expose stack traces or secrets."),
    ("appcrash", "Application errors: application crash", "application",
     "Record the exact action, timestamp, client version, and visible error code. Check application logs and recent releases. Reproduce in a test environment. Do not restart production services without an authorised operator."),
    ("dbconnect", "Database connectivity: connection refused or timeout", "database",
     "Check database service health, configured host and port, network rules, and connection-pool exhaustion. Never paste passwords or connection strings into tickets. Escalate before changing production configuration."),
    ("dbauth", "Database connectivity: authentication failure", "database",
     "Verify the application uses the expected secret reference and that its database account is enabled with required permissions. Never request passwords in tickets. Secret rotation requires an authorised administrator."),
    ("login", "Login and authentication: invalid credentials or locked account", "authentication",
     "Check username format and account lock status, and review identity-provider availability. Use the approved password-reset or account-unlock process. Never ask for passwords or one-time codes."),
]

_client = None
_collection = None


def get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        _collection = _client.get_or_create_collection(name="resolveai_kb_v2")
        if _collection.count() == 0:
            _collection.add(
                ids=[doc[0] for doc in SEED_DOCS],
                documents=[doc[3] for doc in SEED_DOCS],
                metadatas=[{"title": doc[1], "category": doc[2]} for doc in SEED_DOCS],
            )
    return _collection


def get_category_key(category):
    category = str(category).lower()
    if "application" in category or "app error" in category:
        return "application"
    if "database" in category or "db" in category:
        return "database"
    if "authentication" in category or "login" in category:
        return "authentication"
    return None


def search_knowledge(query, category=None, n_results=3):
    """Search notes; category is explicit so retrieval does not guess it from query text."""
    collection = get_collection()
    category_key = get_category_key(category) if category else None

    kwargs = {
        "query_texts": [query],
        "n_results": min(max(1, n_results), max(1, collection.count())),
    }
    if category_key:
        kwargs["where"] = {"category": category_key}

    result = collection.query(**kwargs)
    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]

    return [
        {"title": metadata.get("title", "Knowledge-base note"), "text": document}
        for document, metadata in zip(documents, metadatas)
    ]
