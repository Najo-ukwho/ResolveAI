
import chromadb

from app.config import CHROMA_PATH


# Each document belongs to one supported ticket category.
SEED_DOCS = [
    (
        "app500",
        "Application errors: HTTP 500",
        "application",
        "An HTTP 500 response means the server encountered an unexpected "
        "condition. Check application logs around the request timestamp, "
        "recent deployments, environment configuration, and upstream "
        "service availability. Capture a request ID. Do not expose "
        "stack traces or secrets."
    ),
    (
        "appcrash",
        "Application errors: application crash",
        "application",
        "Record the exact action, timestamp, client version, and visible "
        "error code. Check application logs and recent releases. "
        "Reproduce in a test environment. Do not restart production "
        "services without an authorised operator."
    ),
    (
        "dbconnect",
        "Database connectivity: connection refused or timeout",
        "database",
        "Check database service health, configured host and port, "
        "network rules, and connection-pool exhaustion. Never paste "
        "passwords or connection strings into tickets. Escalate before "
        "changing production configuration."
    ),
    (
        "dbauth",
        "Database connectivity: authentication failure",
        "database",
        "Verify the application uses the expected secret reference "
        "and that its database account is enabled with required "
        "permissions. Never request passwords in tickets. "
        "Secret rotation requires an authorised administrator."
    ),
    (
        "login",
        "Login and authentication: invalid credentials or locked account",
        "authentication",
        "Check username format and account lock status, and review "
        "identity-provider availability. Use the approved password-reset "
        "or account-unlock process. Never ask for passwords or one-time codes."
    )
]


_client = None
_collection = None


def get_collection():
    global _client, _collection

    if _collection is None:

        _client = chromadb.PersistentClient(
            path=str(CHROMA_PATH)
        )

        # A new collection prevents old documents without
        # category metadata from interfering with filtered retrieval.
        _collection = _client.get_or_create_collection(
            name="resolveai_kb_v2"
        )

        if _collection.count() == 0:

            _collection.add(
                ids=[doc[0] for doc in SEED_DOCS],

                documents=[
                    doc[3] for doc in SEED_DOCS
                ],

                metadatas=[
                    {
                        "title": doc[1],
                        "category": doc[2]
                    }
                    for doc in SEED_DOCS
                ]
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


def search_knowledge(query, n_results=3):

    collection = get_collection()

    # The existing graph.py passes the predicted category
    # together with the ticket description in the query.
    category = get_category_key(query)

    if category is None:
        return []

    result = collection.query(
        query_texts=[query],
        n_results=min(n_results, collection.count()),
        where={
            "category": category
        }
    )

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]

    return [
        {
            "title": metadata["title"],
            "text": document
        }
        for document, metadata in zip(documents, metadatas)
    ]
