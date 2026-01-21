import json
import time
import csv
from auth import check_JWT, get_JWT
from docker import list_repositories, get_images

def write_to_json(data, output_file):
    """
    Writes dictionary data to a JSON file.
    """
    try:
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=4)
        print(f"\nSuccessfully wrote image data to '{output_file}'")
    except IOError as e:
        print(f"Error writing to file {output_file}: {e}")

def convert_json_to_csv(json_file_path, csv_file_path):
    """
    Converts the docker_hub_images.json file into a CSV file.
    """
    try:
        with open(json_file_path, 'r') as f:
            docker_hub_images = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError) as e:
        print(f"Error reading JSON file {json_file_path}: {e}")
        return

    fieldnames = ['repo_name', 'tag_name', 'image_id', 'pushed_date', 'last_pulled', 'pushed_by']
    
    try:
        with open(csv_file_path, 'w', newline='') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for repo_name, tags in docker_hub_images.items():
                for tag_name, details in tags.items():
                    writer.writerow({
                        'repo_name': repo_name,
                        'tag_name': tag_name,
                        'image_id': details.get('image_id', ''),
                        'pushed_date': details.get('pushed_date', ''),
                        'last_pulled': details.get('last_pulled', ''),
                        'pushed_by': details.get('pushed_by', '')
                    })
        print(f"\nSuccessfully converted JSON to CSV: '{csv_file_path}'")
    except IOError as e:
        print(f"Error writing to CSV file {csv_file_path}: {e}")


if __name__ == "__main__":
    org_namespace = "lhtrade" 
    
    jwt_token = check_JWT()
    if not jwt_token:
        jwt_token = get_JWT()

    if jwt_token:
        print("\nJWT successfully retrieved.")
        
        repos = list_repositories(org_namespace)
        if repos:
            print(f"\nRepositories in '{org_namespace}':")
            docker_hub_images = {}
            for repo_name in repos:
                print(f"  Fetching images for repository: {repo_name}")
                images = get_images(org_namespace, repo_name)
                if images:
                    docker_hub_images[repo_name] = images
                time.sleep(0.1) 

            if docker_hub_images:
                json_output_file = "docker_hub_images.json"
                csv_output_file = "docker_hub_images.csv"
                
                write_to_json(docker_hub_images, json_output_file)
                convert_json_to_csv(json_output_file, csv_output_file)
            else:
                print("\nNo image data collected.")
        else:
            print(f"\nFailed to retrieve repositories for '{org_namespace}'.")
    else:
        print("\nFailed to retrieve JWT.")
