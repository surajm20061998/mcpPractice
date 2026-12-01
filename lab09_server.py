# MCP Security

# MCP security is particularly important because LLMs are capable of requesting actions against real systems. 
# An MCP tool might be able to read documents, execute SQL, send emails, modify files or perform financial transactions. 
# The LLM should never be treated as a trusted security boundary.

# MCP Trust Boundaries

# User
#   │
#   ▼
# LLM
#   │
#   │ Untrusted tool request
#   ▼
# Host Application
#   │
#   ├── Tool allowlist
#   ├── Argument validation
#   ├── User approval
#   └── Execution limits
#   │
#   ▼
# MCP Server
#   │
#   ├── Authentication
#   ├── Authorization
#   ├── Input validation
#   └── Audit logging
#   │
#   ▼
# Protected Resource

from mcp.server.fastmcp import FastMCP
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mcp = FastMCP("secure-document-server")

DOCUMENTS = {
    "doc1" : "Public Company Information",
    "doc2" : "Confidential Financial Infromation"
}

@mcp.tool()
def list_documents() -> list[str] : 
    """List available document identifiers"""
    return list(DOCUMENTS.keys())

@mcp.tool()
def read_document(document_id : str) -> str :
    """Read a document using its identifier"""
    if document_id not in DOCUMENTS:
        raise ValueError("Document Not Found")
    logger.info("Reading document : %s", document_id)
    return DOCUMENTS[document_id]

@mcp.tool()
def delete_document(document_id: str) -> str :
    """Permanently Delete a Document"""
    if document_id not in DOCUMENTS:
        raise ValueError("Document Not Found")
    del DOCUMENTS[document_id]
    logger.warning("Deleted document %s", document_id)
    return "Document deleted successfully"

if __name__ == "__main__":
    mcp.run(transport="stdio")