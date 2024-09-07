# Character Prototyping Experiments

This project aims to provide a streamlined environment for character prototyping using various language models (LLMs) like GPT, Anthropic's Claude, Mistral, and others, with file management integrated through Google Drive and Firebase for secure user authentication.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/iCog-Labs-Dev/character-prototyping.git
```

### 2. Install the required dependencies

Make sure you have `Python 3.x` installed. Navigate to the project directory and run the following command to install all required dependencies:

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables

1. **Rename the `.env.example` file** to `.env` and modify it to add your own credentials:
   
   ```bash
   cp .env.example .env
   ```

2. **Fill in the `.env` file** with your own values.

   You will need API keys and credentials from several services to get the project running.

   - To set up Google Drive service accounts, you will need to download credentials as described in [this article](https://ragug.medium.com/how-to-upload-files-using-the-google-drive-api-in-python-ebefdfd63eab). Use the client email found in the credentials file to share the `Character_prompts` folder with the service account.

   - Firebase and API keys are used for authentication and accessing the database.

### 4. Environment Variable Details

Here's an example of the environment variables needed. Update your `.env` file accordingly:

```
OPENAI_API_KEY=<OPENAI-API-KEY-HERE>
ANTHROPIC_API_KEY=<ANTHROPHIC-API-KEY-HERE>
MISTRALAI_API_KEY=<MISTRALAI-API-KEY-HERE>
HUGGINGFACEHUB_API_TOKEN=<HUGGINGFACEHUB-API-KEY-HERE>
GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH=<GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH>
FIREBASE_DATABASE=<FIREBASE_REALTIME_DATABASE_URL>
FIREBASE_SERVICE_ACCOUNT=<FIREBASE_SERVICE_ACCOUNT_JSON_PATH>
INITIAL_PASSCODE=<INITIAL-PASSCODE-HERE>
```

### Notes:
- **Google Drive Service Account Setup**: Read [this article](https://ragug.medium.com/how-to-upload-files-using-the-google-drive-api-in-python-ebefdfd63eab) to set up the Google Drive API with Python. Once set up, download the credentials JSON file and set the `GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH` in your `.env` file to point to it.

- **Firebase Setup**: Follow this [guide to set up Firebase](https://firebase.google.com/docs/admin/setup) and download your Firebase service account JSON file. Then set `FIREBASE_SERVICE_ACCOUNT` and `FIREBASE_DATABASE` with the appropriate values from Firebase.

- **API Keys**: You will need to obtain API keys from:
  - OpenAI ([OpenAI API](https://platform.openai.com/overview))
  - Anthropic ([Anthropic](https://www.anthropic.com/))
  - Mistral AI
  - Hugging Face ([Hugging Face Hub](https://huggingface.co/))

### 5. Share Google Drive Folder

Make sure to share the `Character_prompts` folder on Google Drive with the **client email** found in your Google service account credentials file.

### 6. Run the Application

After everything is set up, you can start the server by running the following command:

```bash
streamlit run main.py
```

This will start the application, and you can access it in your browser.