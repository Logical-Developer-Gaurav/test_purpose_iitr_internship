import yaml
from pathlib import Path

# Import the specific functions from our custom modules
from src.data_extraction import process_ich_pdfs
from src.data_cleaning import filter_chunk_noise
from src.data_export import create_structured_dataframe, export_to_parquet

def load_config(config_path="configs/pipeline_config.yaml"):
    """
    Reads the YAML configuration file and returns it as a Python dictionary.
    """
    # 'with' ensures the file is safely closed after reading
    with open(config_path, "r") as file:
        return yaml.safe_load(file)

def run_pipeline():
    """
    The main execution flow. It strings together extraction, cleaning, and exporting.
    """
    print("--- 🚀 Starting the RAG Knowledge Base Pipeline ---")
    
    # ---------------------------------------------------------
    # Phase 0: Load configurations
    # ---------------------------------------------------------
    config = load_config()
    input_folder = config['paths']['input_folder']
    output_file = config['paths']['output_file']
    max_tokens = config['parameters']['max_tokens']
    embedding_model = config['parameters']['embedding_model']

    # ---------------------------------------------------------
    # Phase 1: Data Extraction
    # ---------------------------------------------------------
    chunked_data = process_ich_pdfs(
        folder_path=input_folder, 
        embedding_model=embedding_model,
        max_tokens=max_tokens
    )
    
    # Safety Check: If no data was extracted, halt the pipeline early
    if not chunked_data:
        print("Pipeline stopped: No data extracted.")
        return

    # ---------------------------------------------------------
    # Phase 2: Data Cleaning
    # ---------------------------------------------------------
    clean_chunked_data = filter_chunk_noise(chunked_data)
    
    # Safety Check: If filtering accidentally removed everything, halt the pipeline
    if not clean_chunked_data:
         print("Pipeline stopped: All data was filtered out.")
         return

    # ---------------------------------------------------------
    # Phase 3 & 4: Structuring and Exporting
    # ---------------------------------------------------------
    kb_dataframe = create_structured_dataframe(clean_chunked_data)
    export_to_parquet(kb_dataframe, output_filename=output_file)
            
    print("\n--- ✅ Pipeline Complete ---")

# This standard Python idiom ensures the code inside runs ONLY if this script 
# is executed directly (e.g., via `python main.py`), and not if it is imported elsewhere.
if __name__ == "__main__":
    run_pipeline()