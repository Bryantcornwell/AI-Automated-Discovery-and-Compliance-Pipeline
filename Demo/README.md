# Power Automate Flow Setup
## File Ingestion Flow (one-time run)
1. Create a "New Flow" on Power Automate.
2. Create a new `TargetFolder` variable with the drop-off folder path as the Default value.
3. (optional) Create a new `DatabaseFile` variable for the absolute path to a local database file.
4. Under "Folder" select "Get files in folder" action.
5. Add `%TargetFolder%` to "Folder".
6. Under "File Filter", add the required files separated by a semicolon: `*.pdf;*.doc;*.docx`
7. Add the "For each" in the Loops actions as the 2nd action.
8. Add `%Files%`  to the "Value to iterate" field and replaced `Currentitem` with `CurrentFile`.
9. Since Power Automate only use up to 3.4 Python for its "Run Python script" action, use the "Run PowerShell script" action under Scripting with the following script.
### PowerShell Script
If using an isolated Python environment, the following are the commands for process replication:

    $env:UV_PROJECT_ENVIRONMENT = "C:\Users\<Your_Local_User>\<...>\<Your_Project>\.venv"
    & "C:\Users\<Your_Local_User>\<...>\<Your_Project>\.venv\Scripts\activate.ps1"
    $PythonOutput = uv run "C:\Users\<Your_Local_User>\<...>\<Your_Project>\Scripts\extract.py" --file_path "%CurrentFile.FullName%" --db_path "%DatabaseFile%"
    Write-Output $PythonOutput

10. Add "Convert JSON to custom object" action the `%PowershellOutput%` to the JSON field and replace the variable produced to `DocumentMetadata`.
11. Add "If" Conditional action and "Move file(s)" action to send the `%CurrentFile%` to a "Manual Review" directory if the `DocumentMetadata` has a status of "Error" or review of "Yes".
12. The final "Else" and "Move file(s)" actions in the loop will move the `%CurrentFile%` to a "Processed" directory for downstream archival.
## Automated File Ingestion Flow (continuously running)
1. Generate a copy of the File Ingestion Flow
2. Wrap the whole flow into a "Loop condition" command where the value is always True.
3. Add a "Get files in folder" as the first step above the loop.
4. Add two "Set variable" actions directly below. Set "InitialCount" variable to `%Get_files_in_folder.Count%` out and "NewCount" variable to `0`. 
5. Add another "Loop condition" action as the first step within the True loop with conditions `%NewCount% > %InitialCount%`.
6. Add "Wait" action as a first step to reduce stress on hardware. 
7. Put the "Get files in folder" action below into this loop.
8. The final "Set variable" action will be added below to update "NewValue" to `%Files.Count%`.