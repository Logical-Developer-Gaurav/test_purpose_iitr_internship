import os
from pathlib import Path
from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker
from transformers import AutoTokenizer

def process_ich_pdfs(folder_path: str, embedding_model: str, max_tokens: int = 512):
    """
    Scans a folder for PDFs, converts their layout into structured text, 
    and chunks the text based on a specific embedding model's token limits.
    """
    # Use pathlib for robust, cross-platform path handling
    pdf_directory = Path(folder_path)
    
    # Validation: Ensure the directory exists before starting
    if not pdf_directory.exists() or not pdf_directory.is_dir():
        print(f"Error: The folder '{folder_path}' does not exist.")
        return {}

    print("Initializing Docling DocumentConverter and HybridChunker...")
    
    # DocumentConverter extracts the document layout, tables, and hierarchy
    converter = DocumentConverter()
    
    # We load the tokenizer for our specific embedding model.
    # This ensures that when we chunk the text, no chunk will exceed what the model can handle later.
    tokenizer = AutoTokenizer.from_pretrained(embedding_model)
    
    # HybridChunker intelligently splits the document while respecting natural boundaries (like paragraphs)
    chunker = HybridChunker(tokenizer=tokenizer, max_tokens=max_tokens)
    
    # Dictionary to store the results in the format: { "filename.pdf": [chunk1, chunk2, ...] }
    all_document_chunks = {}

    # Iterate through all files ending in .pdf in the specified directory
    for pdf_path in pdf_directory.glob("*.pdf"):
        print(f"\nProcessing: {pdf_path.name}...")
        
        try:
            # 1. Parse the PDF into a structured document object
            conversion_result = converter.convert(str(pdf_path))
            parsed_document = conversion_result.document
            
            # 2. Pass the parsed document through the chunker
            # We convert the generator output to a list so it can be easily stored and iterated over
            chunks = list(chunker.chunk(parsed_document))                        
            
            # 3. Store the list of chunks mapped to the original filename
            all_document_chunks[pdf_path.name] = chunks   
            print(f" Successfully extracted {len(chunks)} logical chunks.")    
            
        except Exception as e:
            # Catching exceptions prevents a single corrupted PDF from crashing the entire pipeline
            print(f" Failed to process {pdf_path.name}. Error: {e}")

    print("\nBatch processing complete.")
    return all_document_chunks                                    