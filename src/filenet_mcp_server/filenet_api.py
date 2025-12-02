import requests
import base64
import sys

def get_bearer_token(zen_host, username, password):
    auth_url = f"{zen_host}/v1/preauth/validateAuth"
    headers = {"username": username, "password": password}
    resp = requests.get(auth_url, headers=headers, verify=False)
    resp.raise_for_status()
    token = resp.json().get("accessToken")
    if not token:
        raise Exception("No accessToken returned.")
    return token


def get_download_url(graphql_url, token, repository_id, document_id):
    query = """
    query GetDocumentContent($repoId: String!, $docId: String!) {
      document(repositoryIdentifier: $repoId, identifier: $docId) {
        mimeType
        contentElements {
          ... on ContentTransfer {
            downloadUrl 
          }
        }
      }
    }
    """
    variables = {"repoId": repository_id, "docId": document_id}
    resp = requests.post(
        graphql_url,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json={"query": query, "variables": variables},
        verify=False,
    )
    resp.raise_for_status()

    data = resp.json()
    content_elements = (
        data.get("data", {})
            .get("document", {})
            .get("contentElements", [])
    )
    print("Data : {}".format(data))
    document_data = data.get("data", {}).get("document", {})
    mimeType = document_data.get('mimeType', '')
    
    if not content_elements:
        raise Exception("No content elements found.")

    relative = content_elements[0]["downloadUrl"]
    base_path = graphql_url.rsplit("/", 1)[0]
    return {"document_url": base_path + relative, "mimeType": mimeType}


def download_content(download_url, token):
    resp = requests.get(
        download_url,
        headers={"Authorization": f"Bearer {token}", "Accept": "*/*"},
        verify=False,
    )
    resp.raise_for_status()
    return resp.content


def convert_to_base64(binary_content):
    return base64.b64encode(binary_content).decode("utf-8")
