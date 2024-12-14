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

### 4. Environment Variable Details

Here's an example of the environment variables needed. Update your `.env` file accordingly:

```
OPENAI_API_KEY=<OPENAI-API-KEY-HERE>
ANTHROPIC_API_KEY=<ANTHROPHIC-API-KEY-HERE>
MISTRALAI_API_KEY=<MISTRALAI-API-KEY-HERE>
HUGGINGFACEHUB_API_TOKEN=<HUGGINGFACEHUB-API-KEY-HERE>
GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH=<GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH>
INITIAL_PASSCODE=<INITIAL-PASSCODE-HERE>

LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=<your_langchain_api_key>
LANGCHAIN_PROJECT=<your_langchain_project> optional
```

### Notes:

- **Google Drive Service Account Setup**: Read [this article](https://ragug.medium.com/how-to-upload-files-using-the-google-drive-api-in-python-ebefdfd63eab) to set up the Google Drive API with Python. Once set up, download the credentials JSON file and set the `GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH` in your `.env` file to point to it.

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
flask run (--debug)
```

This will start the application, and you can access it in your browser.

## Installation using Docker

### 1. Clone the repository

```bash
git clone https://github.com/iCog-Labs-Dev/character-prototyping.git
```

### 2. Setup Environment Variables

1. **Rename the `.env.example` file** to `.env` and modify it to add your own credentials:

   ```bash
   cp .env.example .env
   ```

2. **Fill in the `.env` file** with your own values.

   You will need API keys and credentials from several services to get the project running.

   - To set up Google Drive service accounts, you will need to download credentials as described in [this article](https://ragug.medium.com/how-to-upload-files-using-the-google-drive-api-in-python-ebefdfd63eab). Use the client email found in the credentials file to share the `Character_prompts` folder with the service account.

### 3. Environment Variable Details

Here's an example of the environment variables needed. Update your `.env` file accordingly:

```
OPENAI_API_KEY=<OPENAI-API-KEY-HERE>
ANTHROPIC_API_KEY=<ANTHROPHIC-API-KEY-HERE>
MISTRALAI_API_KEY=<MISTRALAI-API-KEY-HERE>
HUGGINGFACEHUB_API_TOKEN=<HUGGINGFACEHUB-API-KEY-HERE>
GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH=<GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH>
INITIAL_PASSCODE=<INITIAL-PASSCODE-HERE>

LANGCHAIN_TRACING_V2=true
LANGCHAIN_ENDPOINT=https://api.smith.langchain.com
LANGCHAIN_API_KEY=<your_langchain_api_key>
LANGCHAIN_PROJECT=<your_langchain_project> optional
```

### Notes:

- **Google Drive Service Account Setup**: Read [this article](https://ragug.medium.com/how-to-upload-files-using-the-google-drive-api-in-python-ebefdfd63eab) to set up the Google Drive API with Python. Once set up, download the credentials JSON file and set the `GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH` in your `.env` file to point to it.

- **API Keys**: You will need to obtain API keys from:
  - OpenAI ([OpenAI API](https://platform.openai.com/overview))
  - Anthropic ([Anthropic](https://www.anthropic.com/))
  - Mistral AI
  - Hugging Face ([Hugging Face Hub](https://huggingface.co/))

### 4. Share Google Drive Folder

Make sure to share the `Character_prompts` folder on Google Drive with the **client email** found in your Google service account credentials file.

### 5. Run the Application with Docker

1. **Ensure Docker Desktop is installed and running** on your machine. Docker Desktop includes both Docker and Docker Compose. You can download it from [Docker's official website](https://www.docker.com/products/docker-desktop). Make sure to start Docker Desktop before proceeding with the next steps.

2. **Build and run the application** using Docker Compose:

   ```bash
   docker compose up --build
   ```

   This command will build the Docker image and start the application. You can access it in your browser at `http://localhost:5000`.

3. **Stop the application** by pressing `Ctrl+C` in the terminal where Docker Compose is running, or by executing:

   ```bash
   docker compose down
   ```
