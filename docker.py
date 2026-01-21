import requests
from auth import check_JWT, get_JWT

def list_repositories(namespace: str):
    """
    List the repositories in the given organization. The purpose of JWT is to get the repositories.
    You can utilize the endpoint "https://hub.docker.com/v2/namespaces/{namespace}/repositories".
    """
    jwt_token = check_JWT()
    if not jwt_token:
        jwt_token = get_JWT()

    if not jwt_token:
        print("Could not obtain JWT token. Aborting.")
        return None

    repositories = []
    url = f"https://hub.docker.com/v2/namespaces/{namespace}/repositories?page_size=100"
    headers = {
        "Authorization": f"Bearer {jwt_token}"
    }

    while url:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            for repo in data.get('results', []):
                repositories.append(repo.get('name'))
            url = data.get('next')
        else:
            print(f"Error fetching repositories: {response.status_code} - {response.text}")
            return None
    
    return repositories

from datetime import datetime

def get_images(namespace: str, repository_name: str):
    """
    Get all the images (tags) in the given {repository_name} from Docker Hub.
    """
    jwt_token = check_JWT()
    if not jwt_token:
        jwt_token = get_JWT()

    if not jwt_token:
        print("Could not obtain JWT token. Aborting image retrieval.")
        return None

    image_details = {}
    url = f"https://hub.docker.com/v2/namespaces/{namespace}/repositories/{repository_name}/tags?page_size=100"
    headers = {
        "Authorization": f"Bearer {jwt_token}"
    }

    while url:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data = response.json()
            for tag_info in data.get('results', []):
                tag_name = tag_info.get('name')
                
                pushed_date = tag_info.get('last_updated')
                if pushed_date:
                    pushed_date = datetime.fromisoformat(pushed_date.replace('Z', '')).date().isoformat()

                last_pulled = tag_info.get('tag_last_pulled')
                if last_pulled:
                    last_pulled = datetime.fromisoformat(last_pulled.replace('Z', '')).date().isoformat()

                image_details[tag_name] = {
                    "image_id": tag_info.get('id'),
                    "pushed_date": pushed_date,
                    "pushed_by": tag_info.get('last_updater_username'),
                    "last_pulled": last_pulled
                }
            url = data.get('next')
        else:
            print(f"Error fetching images for {repository_name}: {response.status_code} - {response.text}")
            return None
    
    return image_details


