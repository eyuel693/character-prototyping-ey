# Character Prototyping

This is a demo project for Desi.

## Installation

1. Clone the repository

```bash
git clone https://github.com/abdulmunimjemal/desi_demo.git
```

2. Install the requirements

```bash
pip install -r requirements.txt
```

3. Modify the `.env.example` file to `.env` and add your own values

```bash
cp .env.example .env
```

4. Fill the `.env` file with your own values
#### read [this article](https://ragug.medium.com/how-to-upload-files-using-the-google-drive-api-in-python-ebefdfd63eab) about google service account and download credentials file. 
GDRIVE_SERVICE_ACCOUNT_CREDENTIALS_FILE_PATH

5. share the `Character_prompts` folder with the client_email in the credentials file.

6. Run the server
```bash
streamlit run main.py
```
