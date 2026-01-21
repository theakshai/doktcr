# Docker Hub to ECR Migration Project TODO

This document outlines the actionable steps required to create a script for migrating Docker images from Docker Hub to Amazon ECR.

### 1. Project Setup & Configuration
- [ ] Initialize a new directory for the migration script and related files.
- [ ] Create a configuration file (e.g., `.env`, `config.json`) to store variables instead of hardcoding them. This should include:
    - `AWS_REGION`
    - `AWS_ACCOUNT_ID`
    - `DOCKER_HUB_ORG` (e.g., "lhtradebuild")
    - `INPUT_JSON_PATH` (path to `docker_hub_images.json`)
- [ ] Set up a Python virtual environment and create a `requirements.txt` file. Likely libraries will be `boto3` for AWS interaction.
- [ ] Create the main script file (e.g., `migrate.py`).

### 2. Prerequisite & Security
- [ ] Create a dedicated IAM user or role for the migration script with the necessary ECR permissions (`ecr:GetAuthorizationToken`, `ecr:CreateRepository`, `ecr:PutImage`, etc.).
- [ ] Generate a Docker Hub Access Token with "Read" permissions to use for authentication, and store it securely (e.g., in an environment variable, not in the code).

### 3. Script Development: Core Logic
- [ ] **Authentication:**
    - [ ] Implement a function to authenticate with AWS ECR using Boto3 or the AWS CLI (`aws ecr get-login-password`).
    - [ ] Implement a function to authenticate with Docker Hub using the access token.
- [ ] **Input Processing:**
    - [ ] Load and parse the `docker_hub_images.json` file.
- [ ] **Image Filtering:**
    - [ ] Implement flexible filtering logic to decide which images to migrate. This is crucial to avoid migrating hundreds of old or unnecessary images. Consider filters for:
        - [ ] Excluding tags that contain `-SNAPSHOT`.
        - [ ] Migrating images only within a certain date range (using the `pushed_date`).
        - [ ] Migrating images that were pulled at least once (using `last_pulled`).
        - [ ] A manual "allow list" of images/tags for precise control.
- [ ] **Migration Loop:** For each image that passes the filters:
    - [ ] Construct the full source image URI (e.g., `lhtradebuild/oms:2.5.2`).
    - [ ] **Pull:** Execute the `docker pull` command.
    - [ ] **ECR Repository Management:**
        - [ ] Check if the corresponding ECR repository (e.g., `oms`) exists.
        - [ ] If not, create it using `boto3`. Configure it with `tagImmutability: 'IMMUTABLE'` and `imageScanningConfiguration: { scanOnPush: true }` for best practice.
    - [ ] **Tagging:**
        - [ ] Construct the new ECR image URI (e.g., `<aws_account_id>.dkr.ecr.<region>.amazonaws.com/oms:2.5.2`).
        - [ ] Execute the `docker tag` command to apply the new ECR tag to the pulled image.
    - [ ] **Push:** Execute the `docker push` command to push the newly tagged image to ECR.
    - [ ] **Verification:**
        - [ ] (Optional but recommended) Get the image digest after pulling and verify it matches the digest reported in ECR after the push to ensure integrity.

### 4. Script Features & Usability
- [ ] **Logging:** Add comprehensive logging to output the status of each image (e.g., `SKIPPED`, `PULLED`, `PUSHED`, `FAILED`) to both the console and a log file.
- [ ] **Error Handling:** Wrap Docker and AWS commands in `try...except` blocks to gracefully handle errors (e.g., image not found, push access denied) without crashing the entire script.
- [ ] **Dry Run Mode:** Implement a `--dry-run` command-line argument that prints all the commands and actions the script would take without actually executing them. This is essential for testing.

### 5. Post-Migration Actions
- [ ] **Update Deployments:** Create a plan to update all CI/CD pipelines, Kubernetes manifests, Docker Compose files, and other systems to point to the new ECR image URIs.
- [ ] **Setup ECR Lifecycle Policies:** After migration, configure ECR Lifecycle Policies in the AWS console to automatically clean up old or untagged images to manage costs. For example, "expire images older than 180 days".
- [ ] **Documentation:** Create a `README.md` file explaining how to install dependencies, configure environment variables, and run the script (including the `--dry-run` option).
