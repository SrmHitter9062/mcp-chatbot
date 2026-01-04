from pydantic import Field
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base

mcp = FastMCP("DocumentMCP", log_level="INFO")


docs = {
    "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
    "report.pdf": "The report details the state of a 20m condenser tower.",
    "financials.docx": "These financials outline the project's budget and expenditures.",
    "outlook.pdf": "This document presents the projected future performance of the system.",
    "plan.md": "The plan outlines the steps for the project's implementation.",
    "spec.txt": "These specifications define the technical requirements for the equipment.",
}

# mcp server contains TRP - tools, resources, prompts
# TODO: Write a tool to read a doc
@mcp.tool(
    name = "read_doc_contents",
    description="Read the contents of a document and return it as string."
)
#Tool definition
def read_document(
    doc_id:str = Field(description="The ID of the document to read")
):
    # Return the contents of the document
    if doc_id not in docs:
        return ValueError(f"Document with id {doc_id} not found.")
    return docs[doc_id]


# TODO: Write a tool to edit a doc

@mcp.tool(
    name = "edit_document",
    description="Edit the contents of a document and return the updated contents as string."
)

def edit_document(
    doc_id:str = Field(description="The ID of the document to edit"),
    old_content:str = Field(description="Text to replace in the document, must match exactly including whitespace"),
    new_content:str = Field(description="The new content to write to the document")
):
    # Edit the contents of the document
    if doc_id not in docs:
        return ValueError(f"Document with id {doc_id} not found.")
    docs[doc_id] = docs[doc_id].replace(old_content, new_content)
    return docs[doc_id]

# Write a resource to return all doc id's
# resource 1
@mcp.resource(
    "docs://documents",
    mime_type="application/json",
)
def list_documents()-> list[str]:
    return list(docs.keys())

# Write a resource to return the contents of a particular doc

@mcp.resource(
    "docs://documents/{doc_id}",
    mime_type="text/plain",
)
def get_document(doc_id: str) -> str:
    if doc_id not in docs:
        raise ValueError(f"Document with id {doc_id} not found.")
    return docs[doc_id]

@mcp.prompt(
    name="format",
    description="Rewrite a document in markdown format."
)
def rewrite_doc_md(
    doc_id: str = Field(description="The ID of the document to rewrite")
) -> list[base.Message]:
    prompt = f"""
    Rewrite the following document in markdown format:    
    {docs[doc_id]}    
    """
    return [base.Message(role="user", content=prompt)]


# TODO: Write a prompt to summarize a doc


if __name__ == "__main__":
    mcp.run(transport="stdio")
