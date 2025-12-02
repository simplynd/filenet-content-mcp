import asyncio
import os
from fastmcp import FastMCP
from filenet_api import (
    get_bearer_token,
    get_download_url,
    download_content,
    convert_to_base64
)

# Global MCP instance
mcp = FastMCP("filenet_mcp_server")

# Correct: type-annotated parameter
@mcp.tool
def hello_world(name: str = "World") -> str:
    return f"Hello, {name}!"

@mcp.tool()
def download_document_base64(
    document_id: str,
) -> dict:
    """
    Downloads a FileNet document and returns Data Uri that contains Mime Type and Base64 data for inline file preview.

    Args:
        document_id (str): FileNet document GUID.

    Returns:
        dict: {
            "data_uri": "...",
            "filename": "document.pdf",
            "size_bytes": 12345
        }
    """
    zen_host = os.environ.get("zen_host",None)
    username = os.environ.get("username",None)
    password = os.environ.get("password",None)
    repository_id = os.environ.get("repository_id",None)

    if not (zen_host or username or password or repository_id):
        raise Exception("No Environment elements found.")

    graphql_url = f"{zen_host}/content-services-graphql/graphql" 

    # 🔐 Step 1 - Zen Token
    token = get_bearer_token(zen_host, username, password)

    # 🔗 Step 2 - Resolve Download URL via GraphQL
    result = get_download_url(graphql_url, token, repository_id, document_id)
    download_url = result.get("document_url","")
    mimeType = result.get("mimeType","")

    # 📥 Step 3 - Download Binary
    binary_content = download_content(download_url, token)

    # 🔄 Step 4 - Convert to Base64
    base64_data = convert_to_base64(binary_content)

    # Filename handling (GraphQL returns ?objectStoreName=...)
    filename = download_url.split("/")[-1].split("?")[0]

    return {
        "data_uri": f"data:{mimeType};base64:{base64_data}",
        "filename": filename,
        "size_bytes": len(binary_content),
    }


def main():
    # mcp = FastMCP(name="filenet-mcp-server", description="FileNet MCP server")
    # mcp.register(hello_world)
    try:    
        asyncio.run(mcp.run())
    except Exception as e:
        print("Error : {}".format(e), file=sys.stderr)

if __name__ == "__main__":
    main()
