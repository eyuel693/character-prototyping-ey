import io
import logging
import os
import shutil

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaIoBaseUpload

from app.chatbot.utils import graceful_shutdown


def folder_exists_locally(folder_path):
    """
    Check if a folder exists locally.

    Args:
        folder_path (str): The folder path to be checked if it exists locally

    Returns:
        a boolean value of true if folder exists locally and false if folder does not exist
    """
    return os.path.exists(folder_path) and os.path.isdir(folder_path)


class DriveManager:
    def __init__(self, service_account_file, scopes):
        """
        Initialize the Google Drive API service using the service account credentials.

        Args:
            service_account_file (str): Path to the service account file.
            scopes (list[str]): List of scopes required for the Google Drive API.
        """
        self.service_account_file = service_account_file
        self.scopes = scopes
        self.credentials = service_account.Credentials.from_service_account_file(self.service_account_file, scopes=self.scopes)
        self.drive_service = build('drive', 'v3', credentials=self.credentials)
        self.logger = logging.getLogger(__name__)

        # Download and save prompts from Google Drive
        current_directory = os.getcwd()
        self.download_folder_by_name("Character_prompts", os.path.join(current_directory, "Character_prompts"))

    def get_folder_id_by_name(self, folder_name, parent_folder_id=None):
        """
        Retrieve the folder ID by its name.

        Args:
            folder_name (str): The name of the folder to retrieve.
            parent_folder_id (str, optional): The ID of the parent folder to search within.

        Returns:
            str: The folder ID if found, otherwise None.
        """
        query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"

        if parent_folder_id:
            query += f" and '{parent_folder_id}' in parents"

        results = self.drive_service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])

        if not items:
            print(f"Folder with name '{folder_name}' not found.")
            return None

        return items[0]['id']

    def create_folder(self, folder_name, parent_folder_name=None):
        """
        Create a folder in Google Drive using a parent folder name.

        Args:
            folder_name (str): The name of the folder to be created.
            parent_folder_name (str, optional): The name of the parent folder.

        Returns:
            str: The ID of the created folder.
        """
        parent_folder_id = None
        if parent_folder_name:
            parent_folder_id = self.get_folder_id_by_name(parent_folder_name)
            if not parent_folder_id:
                print(f"Parent folder '{parent_folder_name}' not found.")
                return None

        folder_metadata = {
            'name': folder_name,
            "mimeType": "application/vnd.google-apps.folder",
            'parents': [parent_folder_id] if parent_folder_id else []
        }

        created_folder = self.drive_service.files().create(body=folder_metadata, fields='id').execute()
        print(f'Created Folder ID: {created_folder["id"]}')
        return created_folder["id"]

    def save_log_file(self,
                      log_content,
                      log_filename,
                      parent_folder_name,
                      model,
                      psychological_theory):
        """
        Save a log file in the 'Character_prompts/logs' folder.

        Args:
            log_content (str): The content of the log file.
            log_filename (str): The name of the log file.
            parent_folder_name (str): The name of the parent folder.
            model (str): The model information to include in the log.
            psychological_theory (str): The psychological theory information to include in the log.
        """
        try:
            # Get or create the 'Character_prompts' folder
            parent_folder_id = self.get_folder_id_by_name('Character_prompts')
            if not parent_folder_id:
                print("Creating 'Character_prompts' folder...")
                parent_folder_id = self.create_folder('Character_prompts')

            # Get or create the 'logs' subfolder within 'Character_prompts'
            logs_folder_id = self.get_folder_id_by_name('logs', parent_folder_id)
            if not logs_folder_id:
                print("Creating 'logs' folder...")
                logs_folder_id = self.create_folder('logs', 'Character_prompts')

            # Prepare the log content as bytes
            log_content_bytes = (f"Model: {model}\n\n"
                                 f"Psychological Theory: {psychological_theory}\n\n"
                                 f"{log_content}").encode('utf-8')

            # Create the filename in the desired format
            formatted_filename = f"chat_{log_filename}.txt"

            # Now, upload the log file to the 'logs' folder
            file_metadata = {
                'name': formatted_filename,  # Use the formatted filename here
                'parents': [logs_folder_id]
            }

            # Create a MediaIoBaseUpload object for the log content
            log_stream = io.BytesIO(log_content_bytes)
            media = MediaIoBaseUpload(log_stream, mimetype='text/plain')

            # Upload the log file
            uploaded_file = self.drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id'
            ).execute()

            self.logger.debug(f"Successfully uploaded logs to Google Drive with ID: {uploaded_file['id']}")
        except Exception as e:
            self.logger.error(f"Failed to save logs: {e}")

    def download_file(self, file_id, destination_path):
        """
        Download a file from Google Drive by its ID.

        Args:
            file_id (str): The ID of the file to download.
            destination_path (str): The local path where the file will be saved.
        """
        request = self.drive_service.files().get_media(fileId=file_id)
        fh = io.FileIO(destination_path, mode='wb')

        downloader = MediaIoBaseDownload(fh, request)

        done = False
        while not done:
            status, done = downloader.next_chunk()
            print(f"Download {int(status.progress() * 100)}%.")

    def download_folder_by_name(self, folder_name, destination_path):
        """
        Download a folder and its subfolders and files by folder name if it doesn't exist locally.

        Args:
            folder_name (str): The name of the folder to download.
            destination_path (str): The local path where the folder will be saved.
        """
        if folder_exists_locally(destination_path):
            # Remove the folder and its contents if it exists locally
            shutil.rmtree(destination_path)

        # Step 1: Get the folder ID
        folder_id = self.get_folder_id_by_name(folder_name)
        if not folder_id:
            print(f"Folder '{folder_name}' not found.")
            return

        # Step 2: Download the folder and its contents
        self.download_folder_recursive(folder_id, destination_path)

    def download_folder_recursive(self, folder_id, destination_path):
        """
        Recursively download a folder and its subfolders and files.

        Args:
            folder_id (str): The ID of the folder to download.
            destination_path (str): The local path where the folder and its contents will be saved.
        """
        # Ensure the destination path exists
        if not os.path.exists(destination_path):
            os.makedirs(destination_path)

        # List the contents of the folder
        results = self.drive_service.files().list(
            q=f"'{folder_id}' in parents and trashed=false",
            pageSize=1000,
            fields="files(id, name, mimeType)"
        ).execute()

        items = results.get('files', [])

        if not items:
            print(f"Folder with ID '{folder_id}' is empty.")
            return

        for item in items:
            file_name = item['name']
            file_id = item['id']
            mime_type = item['mimeType']

            # Skip the 'logs' folder
            if mime_type == 'application/vnd.google-apps.folder' and file_name.lower() == 'logs':
                print(f"Skipping folder: {file_name}")
                continue

            if mime_type == 'application/vnd.google-apps.folder':
                # Create a directory for the subfolder
                subfolder_path = os.path.join(destination_path, file_name)
                print(f"Creating folder: {subfolder_path}")
                os.makedirs(subfolder_path, exist_ok=True)

                # Recursively download the subfolder
                self.download_folder_recursive(file_id, subfolder_path)
            else:
                # It's a file, download it
                file_path = os.path.join(destination_path, file_name)
                print(f"Downloading file: {file_path}")
                self.download_file(file_id, file_path)

    def file_exists(self, folder_name, file_name):
        """
        Check if a file exists in the specified folder in Google Drive.

        Args:
            folder_name (str): The name of the folder to check.
            file_name (str): The name of the file to check.

        Returns:
            bool: True if the file exists, False otherwise.
        """
        folder_id = self.get_folder_id_by_name(folder_name)
        if not folder_id:
            return False

        query = f"'{folder_id}' in parents and name='{file_name}' and trashed=false"
        results = self.drive_service.files().list(q=query, spaces='drive', fields='files(id, name)').execute()
        files = results.get('files', [])
        return len(files) > 0

    def load_prompts(self, base_path="Character_prompts"):
        """
        Load all prompts used in the pipeline from local storage.

        Args:
            base_path (str): The base path where the prompts are stored.

        Returns:
            dict[str, str]: A dictionary mapping prompt identifiers (keys) to the file contents (values).
        """
        prompts = {}
        prompts_paths = {
            "prompt1": os.path.join(base_path, 'prompts6/prompt1_6.txt'),
            "prompt2": os.path.join(base_path, 'prompts6/prompt2_6.txt'),
            "prompt3": os.path.join(base_path, 'prompts6/prompt3_5.txt'),
            "prompt6": os.path.join(base_path, 'prompts6/prompt6_5.txt'),
            "sliding_scale": os.path.join(base_path, 'prompts6/sliding_scale.txt'),
            "psych_theory": os.path.join(base_path, 'prompts6/psi_theory.txt'),
            "character_description": os.path.join(base_path, 'prompts6/character_description.txt'),
            "long_goals": os.path.join(base_path, 'prompts6/long_goals.txt'),
            "immediate_goals": os.path.join(base_path, 'prompts6/immediate_goals.txt'),
            "cga_subpersonality": os.path.join(base_path, 'prompts6/cga_subpersonality.txt'),
            "cn_subpersonality": os.path.join(base_path, 'prompts6/cn_subpersonality.txt'),
            "sbl_subpersonality": os.path.join(base_path, 'prompts6/sbl_subpersonality.txt'),
            'arm_animations': os.path.join(base_path, 'prompts6/arm_animations.txt'),
            'facial_animations': os.path.join(base_path, 'prompts6/facial_animations.txt'),
            'facial_poses': os.path.join(base_path, 'prompts6/facial_poses.txt'),
            'five_factor_model': os.path.join(base_path, 'prompts6/five_factor_model.txt'),
            'spiral_dynamics_theory': os.path.join(base_path, 'prompts6/spiral_dynamics_theory.txt'),
        }

        try:
            for prompt_id, path in prompts_paths.items():
                self.logger.debug(f"Loading file in path: {path}")
                with open(path, 'r', encoding="utf-8") as file:
                    prompts[prompt_id] = file.read()
            self.logger.debug(f"Successfully loaded all prompts from local storage")
            return prompts
        except Exception as e:
            self.logger.error(f"Failed to read prompts: {e}")
            graceful_shutdown("Failed to load prompt templates from local storage")