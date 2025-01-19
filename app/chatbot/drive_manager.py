import io
import logging
import os

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

from app.chatbot.utils import graceful_shutdown

class DriveManager:
    def __init__(self, service_account_file, scopes):
        self.service_account_file = service_account_file
        self.scopes = scopes
        self.credentials = service_account.Credentials.from_service_account_file(self.service_account_file, scopes=self.scopes)
        self.drive_service = build('drive', 'v3', credentials=self.credentials)
        self.logger = logging.getLogger(__name__)

    def get_folder_id_by_name(self, folder_name, parent_folder_id=None):
        query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        if parent_folder_id:
            query += f" and '{parent_folder_id}' in parents"
        results = self.drive_service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])
        if not items:
            print(f"Folder with name '{folder_name}' not found.")
            return None
        return items[0]['id']

    def get_file_id_by_name(self, file_name, folder_id):
        query = f"'{folder_id}' in parents and name='{file_name}' and trashed=false"
        results = self.drive_service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])
        if not items:
            print(f"File with name '{file_name}' not found in folder ID '{folder_id}'.")
            return None
        return items[0]['id']

    def read_file_content(self, file_id):
        request = self.drive_service.files().get_media(fileId=file_id)
        file_stream = io.BytesIO()
        downloader = MediaIoBaseDownload(file_stream, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
        file_stream.seek(0)
        return file_stream.read().decode('utf-8')

    def load_prompts(self, base_folder_name="Character_prompts"):
        prompts = {}
        try:
            base_folder_id = self.get_folder_id_by_name(base_folder_name)
            if not base_folder_id:
                raise RuntimeError(f"Base folder '{base_folder_name}' not found in Google Drive.")

            prompts_paths = {
                "prompt1": 'prompts6/prompt1_6.txt',
                "prompt2": 'prompts6/prompt2_6.txt',
                "prompt3": 'prompts6/prompt3_5.txt',
                "prompt6": 'prompts6/prompt6_5.txt',
                "sliding_scale": 'prompts6/sliding_scale.txt',
                "psych_theory": 'prompts6/psi_theory.txt',
                "character_description": 'prompts6/character_description.txt',
                "long_goals": 'prompts6/long_goals.txt',
                "immediate_goals": 'prompts6/immediate_goals.txt',
                "cga_subpersonality": 'prompts6/cga_subpersonality.txt',
                "cn_subpersonality": 'prompts6/cn_subpersonality.txt',
                "sbl_subpersonality": 'prompts6/sbl_subpersonality.txt',
                'arm_animations': 'prompts6/arm_animations.txt',
                'facial_animations': 'prompts6/facial_animations.txt',
                'facial_poses': 'prompts6/facial_poses.txt',
                'five_factor_model': 'prompts6/five_factor_model.txt',
                'spiral_dynamics_theory': 'prompts6/spiral_dynamics_theory.txt',
            }

            for prompt_id, relative_path in prompts_paths.items():
                folder_name, file_name = os.path.split(relative_path)
                folder_id = self.get_folder_id_by_name(folder_name, base_folder_id)
                if not folder_id:
                    raise RuntimeError(f"Folder '{folder_name}' not found in Google Drive.")
                file_id = self.get_file_id_by_name(file_name, folder_id)
                if not file_id:
                    raise RuntimeError(f"File '{file_name}' not found in Google Drive folder '{folder_name}'.")
                prompts[prompt_id] = self.read_file_content(file_id)

            self.logger.debug(f"Successfully loaded all prompts from Google Drive")
            return prompts
        except Exception as e:
            self.logger.error(f"Failed to read prompts: {e}")
            graceful_shutdown("Failed to load prompt templates from Google Drive")