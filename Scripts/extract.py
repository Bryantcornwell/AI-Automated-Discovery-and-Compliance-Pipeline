import os
import json
import argparse
import sqlite3
import pymupdf
from docx import Document
from openai import OpenAI


def extract_text_from_pdf(path):
    """Extracts raw text from PDF documents."""
    text = ""
    with pymupdf.open(path) as doc:
        for page in doc:
            text += page.get_text()
    return text


def extract_text_from_docx(path):
    """Extracts raw text from Word documents."""
    doc = Document(path)
    return "\n".join([para.text for para in doc.paragraphs])


def process_with_ai(legal_text):
    """Sends extracted text to LLM for structured data extraction."""
    prompt = f"""
    Analyze the following legal document and extract the following details in JSON format:
    - Document_Type
    - Effective_Date
    - Parties (Disclosing/Receiving or Principal/Agent)
    - Governing_Law
    - Key_Summary (2 sentences)
    - Review (If 2 or more of Document_Type, Parties and Governing_Law are Unknown or Not Specified, respond Yes otherwise No)
    
    Just provide a response format of JSON.

    Document Text:
    {legal_text[:4000]} # Limit characters for token efficiency
    """

    response = client.chat.completions.create(
        model="google/gemma-3-4b",
        messages=[{"role": "user", "content": prompt}],
        response_format = {"type": "text"}
        # extra_body={"chat_template_kwargs": {"enable_thinking": False}}
    )

    # Post-processing
    clean_string = response.choices[0].message.content.replace("```json", "").replace("```", "")

    return clean_string

def log_to_database(file_name, ai_output, db_path, status="Success"):
    """Logs the extraction results to a local SQLite database."""
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()

            # If Success, parse the JSON. If Error, set defaults.
            if status == "Success":
                data = json.loads(ai_output)
                # data = ai_output  # Mock Testing
                doc_type = data.get("Document_Type")
                parties = str(data.get("Parties"))  # Convert list/dict to string for storage
                gov_law = data.get("Governing_Law")
            else:
                # For errors, we leave metadata blank but save the error message
                doc_type, parties, gov_law = "N/A", "N/A", "N/A"

            query = """
                INSERT INTO Document_Extraction_Logs 
                (file_name, doc_type, parties, governing_law, status, raw_ai_output)
                VALUES (?, ?, ?, ?, ?, ?)
            """

            if data.get("Review").lower() == "yes":
                status = "Error"
            cursor.execute(query, (file_name, doc_type, parties, gov_law, status, json.dumps(ai_output)))
            conn.commit()
    except Exception as e:
        print(f"Database Logging Error: {str(e)}")


if __name__ == '__main__':
    arg_parser = argparse.ArgumentParser(description="Extract text from PDF/Word documents.")
    arg_parser.add_argument("--file_path", required=True, help="Path to the PDF/Word file.")
    arg_parser.add_argument("--db_path", required=True, help="Path to the Database file.")
    args = arg_parser.parse_args()

    if args.file_path:
        pass
    else:
        print("File path does not exist.")

    # Config variables
    # API_KEY = "your-api-key-here"
    API_KEY = "lm-studio"
    BASE_URL = "http://127.0.0.1:1234/v1/"
    client = OpenAI(base_url=BASE_URL, api_key=API_KEY)

    # Error handling for the main execution
    try:
        file_extension = os.path.splitext(args.file_path)[1].lower()

        if file_extension == ".pdf":
            raw_text = extract_text_from_pdf(args.file_path)
        elif file_extension == ".docx":
            raw_text = extract_text_from_docx(args.file_path)
        else:
            raise ValueError("Unsupported file format.")

        # Perform AI Analysis
        structured_data = process_with_ai(raw_text)

        # ##### MOCK TESTING #####
        # with open(r"..\Reference\test.json", "r") as file:
        #     data = json.load(file)
        # structured_data = data
        # ######## END ########

        # Output results for Power Automate to capture
        print(structured_data)
        # Log data into database
        log_to_database(os.path.basename(args.file_path), structured_data, args.db_path, status="Success")


    except Exception as e:
        error_msg = str(e)
        log_to_database(os.path.basename(args.file_path), error_msg, args.db_path, status="Error")
        print(json.dumps({"error": error_msg, "Document_Type": "Error"}))