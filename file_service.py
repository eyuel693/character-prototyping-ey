import os, sys, time
import logging
from utils import graceful_shutdown

class FileManager:
    """Handle all operations with the local file system"""
    def __init__(self, base_path="./storage"):
        self.base_path = base_path
        self.logger = logging.getLogger(__name__)
        self.prepare_local_storage()

    def prepare_local_storage(self):
        """Ensure the local storage directory exists"""
        try:
            os.makedirs(self.base_path, exist_ok=True)
            self.logger.debug(f"Local storage directory is ready: {self.base_path}")
        except Exception as e:
            self.logger.error(f"Error preparing local storage: {e}")
            graceful_shutdown("Failed to prepare local storage")

    def load_prompts(self):
        """Load all prompts used in the pipeline from local storage"""
        prompts = {}
        prompts_paths = {
            "prompt1": os.path.join(self.base_path, 'templates/prompts6/prompt1_6.txt'),
            "prompt2": os.path.join(self.base_path, 'templates/prompts6/prompt2_6.txt'),
            "prompt3": os.path.join(self.base_path, 'templates/prompts6/prompt3_5.txt'),
            "prompt6": os.path.join(self.base_path, 'templates/prompts6/prompt6_5.txt'),
            "sliding_scale": os.path.join(self.base_path, 'templates/prompts6/sliding_scale.txt'),
            "psych_theory": os.path.join(self.base_path, 'templates/prompts6/psi_theory.txt'),
            "character_description": os.path.join(self.base_path, 'templates/prompts6/character_description.txt'),
            "long_goals": os.path.join(self.base_path, 'templates/prompts6/long_goals.txt'),
            "immediate_goals": os.path.join(self.base_path, 'templates/prompts6/immediate_goals.txt'),
            "subpersonalities": os.path.join(self.base_path, 'templates/prompts6/subpersonalities.txt'),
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

    def save_logs(self, chatlog, filename):
        """Save logs to local storage"""
        try:
            os.makedirs(os.path.join(self.base_path, 'logs'), exist_ok=True)
            log_file_path = os.path.join(self.base_path, 'logs', f'chat_{filename}.txt')
            with open(log_file_path, 'w') as file:
                file.write(chatlog)
            self.logger.debug(f"Successfully saved logs to local storage at {log_file_path}")
        except Exception as e:
            self.logger.error(f"Failed to save logs: {e}")
