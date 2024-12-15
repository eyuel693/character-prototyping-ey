# Character Prototyping Experiments

This project aims to provide a streamlined environment for character prototyping using various language models (LLMs) like GPT, Anthropic's Claude, Mistral, and others, with file management integrated through Google Drive and Firebase for secure user authentication.

## Installation

### 1. Clone the repository and navigate to the directory

```bash
git clone https://github.com/iCog-Labs-Dev/character-prototyping.git
cd character-prototyping
```

### 2. Install the dependencies

Ensure `Python 3.x` is installed, then run:

```bash
pip install -r requirements.txt
```

### 3. Setup Environment Variables

1. Rename the `.env.example` file to `.env`:

   ```bash
   cp .env.example .env
   ```

2. Fill in the `.env` file with your credentials. Example:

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

- Set up Google Drive API by downloading credentials and filling `GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH`. Refer to [this article](https://ragug.medium.com/how-to-upload-files-using-the-google-drive-api-in-python-ebefdfd63eab).
- Share the `Character_prompts` folder with the **service account client email** from the credentials file.

- Obtain API keys from:
  - OpenAI ([OpenAI API](https://platform.openai.com/overview))
  - Anthropic ([Anthropic](https://www.anthropic.com/))
  - Mistral AI
  - Hugging Face ([Hugging Face Hub](https://huggingface.co/))

### 4. Run the Application (Native Installation)

Run the server:

```bash
flask run (--debug)
```

Access the application in your browser at `http://localhost:5000`.

## Installation using Docker

### 1. Clone the repository and navigate to the directory

```bash
git clone https://github.com/iCog-Labs-Dev/character-prototyping.git
cd character-prototyping
```

### 2. Setup Environment Variables

Follow the same instructions as the native installation to configure `.env` files.

### 3. Run the Application with Docker

**Ensure Docker is installed and running**. Then, build and run the application:

```bash
docker compose up --build
```

Access the application in your browser at `http://localhost:5000`.

To stop the application, press `Ctrl+C` or run:

```bash
docker compose down
```
