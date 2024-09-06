import io
import logging

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaIoBaseUpload



class DriveManager:
    def __init__(self, service_account_file, scopes):
        """Initialize the Google Drive API service using the service account credentials."""
        self.service_account_file = service_account_file
        self.scopes = scopes
        self.credentials = service_account.Credentials.from_service_account_file(self.service_account_file, scopes=self.scopes)
        self.drive_service = build('drive', 'v3', credentials=self.credentials)
        self.logger = logging.getLogger(__name__)

    def get_folder_id_by_name(self, folder_name, parent_folder_id=None):
        """Retrieve the folder ID by its name."""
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
        """Create a folder in Google Drive using a parent folder name."""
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

    def save_log_file(self, log_content, log_filename, parent_folder_name):
        """Save a log file in the 'Character_prompts/logs' folder."""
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
            log_content_bytes = log_content.encode('utf-8')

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

            print(f"Uploaded log file with ID: {uploaded_file['id']}")
            self.logger.debug(f"Successfully uploaded logs to Google Drive with ID: {uploaded_file['id']}")
        except Exception as e:
            self.logger.error(f"Failed to save logs: {e}")
