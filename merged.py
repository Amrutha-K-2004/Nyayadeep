import logging
import os
import http.client
import json
import re
from bs4 import BeautifulSoup
from ikapi import IKApi, FileStorage, setup_logging
from dotenv import load_dotenv
import shutil
import uuid

def create_user_specific_directory(base_dir):
    """Create a user-specific directory based on a unique session."""
    user_id = str(uuid.uuid4())  # Generate a unique user ID for this session
    user_download_dir = os.path.join(base_dir, "downloads", user_id)
    user_cleaned_dir = os.path.join(base_dir, "cleaned", user_id)

    os.makedirs(user_download_dir, exist_ok=True)
    os.makedirs(user_cleaned_dir, exist_ok=True)

    return user_download_dir, user_cleaned_dir

def clear_directory(directory):
    """Clear all files and subdirectories in the given directory."""
    if os.path.exists(directory):
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isdir(file_path):
                shutil.rmtree(file_path)  # Remove directory and its contents
            else:
                os.remove(file_path)  # Remove file
        logger.info(f"Directory {directory} has been cleared.")
    else:
        logger.info(f"Directory {directory} does not exist, skipping clearance.")

def process_query(query):
    """
    Fetch, download, save, clean the document based on the given query, and return the cleaned document's filename.

    Parameters:
        query (str): The search query to fetch the document.

    Returns:
        str: The path of the cleaned document.
    """
    # Load environment variables from .env file
    load_dotenv()

    # Logging configuration
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    global logger
    logger = logging.getLogger()

    # Generate unique directories for the user session
    downloads_dir, cleaned_dir = create_user_specific_directory("./")

    # Clear the downloads and cleaned directories before starting the session
    clear_directory(downloads_dir)
    clear_directory(cleaned_dir)

    class DocumentDownloader:
        def __init__(self, api_token, storage_directory, cleaned_directory):
            self.api_token = api_token
            self.storage_directory = storage_directory
            self.cleaned_directory = cleaned_directory
            self.base_url = "api.indiankanoon.org"
            self.headers = {
                'Authorization': f'Token {self.api_token}',
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            }

        def call_api(self, url, method="GET", body=None):
            """Make an API call using the specified method."""
            try:
                connection = http.client.HTTPSConnection(self.base_url)
                if method == "GET":
                    connection.request("GET", url, headers=self.headers)
                elif method == "POST" and body:
                    connection.request("POST", url, body=json.dumps(body), headers=self.headers)
                response = connection.getresponse()
                data = response.read().decode("utf-8")
                connection.close()
                return data
            except Exception as e:
                logger.error(f"Error while making API call: {e}")
                return None

        def fetch_doc(self, doc_id):
            """Fetch a document using its ID."""
            url = f"/doc/{doc_id}/"
            return self.call_api(url, method="POST", body={"doc_id": doc_id})

        def save_doc(self, doc_id, doc_data):
            """Save the document data to a specified directory."""
            doc_path = os.path.join(self.storage_directory, f"{doc_id}.json")
            os.makedirs(os.path.dirname(doc_path), exist_ok=True)
            with open(doc_path, 'w', encoding='utf-8') as file:
                json.dump(doc_data, file, ensure_ascii=False, indent=4)
            logger.info(f"Document {doc_id} saved at {doc_path}")
            return doc_path

        def clean_document(self, doc_path, doc_id):
            """Clean the downloaded document and return the path of the cleaned file."""
            with open(doc_path, 'r', encoding='utf-8') as file:
                raw_data = json.load(file)
            raw_content = raw_data.get("doc", "")

            soup = BeautifulSoup(raw_content, 'html.parser')
            text = soup.get_text(separator="\n")

            text = re.sub(r"NC:\s*\d{4}[:\w]*:\d+\n?", "", text)
            text = re.sub(r"RSA No\.\s*\d+.*", "", text)
            text = re.sub(r"-+\s*\d+\s*-+", "", text)
            text = re.sub(r"\s*\[.*?\]\s*", "", text)
            text = re.sub(r"\n{2,}", "\n", text)
            text = re.sub(r"\s{2,}", " ", text)

            structured_text = ""
            current_section = None
            for line in text.splitlines():
                line = line.strip()
                if line.startswith("Issue") or line.startswith("Facts") or line.startswith("Judgment"):
                    if current_section:
                        structured_text += "\n"
                    current_section = line.split()[0]
                    structured_text += f"\n## {current_section}\n"
                elif line:
                    structured_text += f"{line}\n"

            cleaned_path = os.path.join(self.cleaned_directory, f"{doc_id}_cleaned.txt")
            os.makedirs(os.path.dirname(cleaned_path), exist_ok=True)
            with open(cleaned_path, 'w', encoding='utf-8') as file:
                file.write(structured_text)
            logger.info(f"Cleaned document saved at {cleaned_path}")
            return cleaned_path

        def process_document(self, doc_id):
            """Download, clean, and save a document by its ID."""
            cleaned_file_path = os.path.join(self.cleaned_directory, f"{doc_id}_cleaned.txt")
            
            # Check if the cleaned file already exists
            if os.path.exists(cleaned_file_path):
                logger.info(f"Cleaned document already exists at {cleaned_file_path}")
                return cleaned_file_path

            doc_data = self.fetch_doc(doc_id)
            if doc_data:
                try:
                    doc_json = json.loads(doc_data)
                    if 'errmsg' in doc_json:
                        logger.error(f"Error in fetching document {doc_id}: {doc_json['errmsg']}")
                        return None
                    doc_path = self.save_doc(doc_id, doc_json)
                    cleaned_file_path = self.clean_document(doc_path, doc_id)
                    return cleaned_file_path
                except json.JSONDecodeError as e:
                    logger.error(f"Error decoding JSON for document {doc_id}: {e}")
                    return None
            return None

    class Args:
        token = os.getenv('IKANOON_TOKEN')
        datadir = downloads_dir  # Use user-specific download directory
        maxcites = 0
        maxcitedby = 0
        orig = False
        maxpages = 1
        pathbysrc = False
        numworkers = 1
        addedtoday = False
        fromdate = None
        todate = None
        sortby = None

    # Initialize dependencies
    args = Args()
    setup_logging("info")
    filestorage = FileStorage(args.datadir)
    ikapi = IKApi(args, filestorage)

    # Fetch document IDs based on query
    logger.info(f"Fetching results for query: {query}")
    doc_ids = ikapi.save_search_results(query)
    logger.info(f"Fetched document IDs: {doc_ids}")

    # Log full response for debugging
    logger.info(f"Full search response: {doc_ids}")

    # Process the top document
    if doc_ids:
        downloader = DocumentDownloader(os.getenv('IKANOON_TOKEN'), downloads_dir, cleaned_dir)
        top_doc_id = doc_ids[0]  # Select only the top document
        cleaned_file_path = downloader.process_document(top_doc_id)
        return cleaned_file_path
    else:
        logger.warning("No documents found for the given query.")
        return None

# Example usage
if __name__ == "__main__":
    cleaned_file_path = process_query("CET 2024 August Karnataka Examination Authority")
    if cleaned_file_path:
        print(f"Cleaned document is saved at: {cleaned_file_path}")