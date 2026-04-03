# AI Automated Discovery and Compliance Pipeline

## Project Objective
Build an end-to-end prototype that automates the ingestion and summarization of legal contracts using Generative AI, integrated into a searchable database and a monitoring dashboard.

## Tech Stack
- Power Automate Desktop
- Programming/Scripting Languages: Python and PowerShell
- IDE: PyCharm
- Data Storage: SQLite3 database was used instead of an actual data warehouse Snowflake (Google BigQuery equivalent).
- Generative AI API: LM Studio API (REST API) with "google/gemma-3-4b" model (Gemini related) to connect with openai python module.

## Data Source
- Legal document samples from [Reference](Reference) were generated from https://easylegaldocs.com/. I have plans to expand the dataset further.

## Methodology and Reproduction
### Python Environment and Dependencies
Using the following command line at the project root directory will generate the `uv.lock` file and install all the dependencies:

    uv sync

### Power Automate Flows
For instructions to reproduce the Power Automate flows, see [README.md](Demo/README.md).
### Database
To reproduce the database, run [create_database.py](Scripts/create_database.py).
### LLM Integration
Before integrating an LLM into the [extract.py](Scripts/extract.py), I used [Reference/test.json](Reference/test.json) to perform mock testing the integration of python with the Power Automate flow. I tested a few models using the `openai` python module, but landed on "google/gemma-3-4b" due to the bloat-free response. With the model loaded, I connected to the model via LM Studio API. Within Python, I was able to assign prompt parameters and post-processing for the response.
### Prompt Engineering or Context Engineering
The goal of this prompt was to gather key metadata from documents being processed.
#### Prompt Development
The initial prompt was asking AI to analyze the document text and identify key legal metadata of a document. The JSON format was a must for many reasons including the reduction the LLM runtime and post-processing. After some testing, I added context in paratheses beside each desired feature to avoid misaligned predictions. A character limit was introduced to avoid long computing time for long documents but capture a majority of the desired features. The strict response format was added as I was experiencing issues with the `response_format` parameter within the `openai` python model and selected model. The final touch I added was a Review feature to have the AI determine if a document should be manually reviewed by a human. This is one method for labeling a file to be moved to a "Manual_Review" directory while processing files.   
### Final AI prompt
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
## Progress
### Completed
- [x] Initiated the SQLite database and table schema. (Python script)
- [x] Created a flow on Power Automate to monitor specific folder to extract metadata from files.
- [x] Created PowerShell script to connect to uv python environment not compatible with Power Automate Desktop.
- [x] Added feature to summarize legal documents using Generative AI during file processing.
- [x] Created another flow with a poll loop and wait action to check if new files are in the target directory.
### To-Do
- [ ] Expand the document dataset to further develop metrics. (Option: https://www.clclegalforms.com/)
- [ ] Create a labeled source of truth for the document dataset.
- [ ] Use CoPilot Studio (or alternative) to create an assistant chatbox to initiate the workflows or answer questions about processed documents.
- [ ] Use Power BI (or Tableau) to develop a dashboard to track AI accuracy, AI vs human processing time, and ROI metrics.
- [ ] QoL: Add step to move all files with extensions out-of-scope to a separate directory.