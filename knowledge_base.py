import chromadb
from app.config import CHROMA_PATH

SEED_DOCS = [
 ("app500", "Application errors: HTTP 500",
  "An HTTP 500 response means the server encountered an unexpected condition. Check application logs around the request timestamp, recent deployments, environment configuration, and upstream service availability. Capture a request ID. Do not expose stack traces or secrets."),
 ("appcrash", "Application errors: application crash",
  "Record the exact action, timestamp, client version, and visible error code. Check application logs and recent releases. Reproduce in a test environment. Do not restart production services without an authorised operator."),
 ("dbconnect", "Database connectivity: connection refused or timeout",
  "Check database service health, configured host and port, network rules, and connection-pool exhaustion. Never paste passwords or connection strings into tickets. Escalate before changing production configuration."),
 ("dbauth", "Database connectivity: authentication failure",
  "Verify the application uses the expected secret reference and that its database account is enabled with required permissions. Never request passwords in tickets. Secret rotation requires an authorised administrator."),
 ("login", "Login and authentication: invalid credentials or locked account",
  "Check username format and account lock status, and review identity-provider availability. Use the approved password-reset or account-unlock process. Never ask for passwords or one-time codes.")
]

_client = None
_collection = None

def get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=str(CHROMA_PATH))
        _collection = _client.get_or_create_collection("resolveai_kb")
        if _collection.count() == 0:
            _collection.add(
                ids=[d[0] for d in SEED_DOCS],
                documents=[d[2] for d in SEED_DOCS],
                metadatas=[{"title": d[1]} for d in SEED_DOCS])
    return _collection

def search_knowledge(query, n_results=3):
    result = get_collection().query(query_texts=[query], n_results=n_results)
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    return [{"title": m["title"], "text": d} for d, m in zip(docs, metas)]
