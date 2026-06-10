import pandas as pd

def create_structured_dataframe(filtered_document_chunks):
    """
    Flattens the dictionary of chunks into a structured pandas DataFrame
    with unique IDs, document titles, and text contents.
    """
    print("\nStructuring data into a DataFrame...")
    
    # We build a list of dictionaries because appending to a standard Python list 
    # is much faster than appending to a pandas DataFrame row-by-row.
    data_rows = []
    
    for filename, chunks in filtered_document_chunks.items():
        
        # Clean the filename to serve as a human-readable document title
        document_title = filename.replace('.pdf', '')
        
        # enumerate gives us both an index (0, 1, 2) and the chunk object
        for index, chunk in enumerate(chunks):
            
            # Create a unique, zero-padded ID for vector database indexing
            # index + 1 ensures we start counting at 1. :03d forces leading zeros (e.g., 001, 012)
            chunk_id = f"{document_title}_chunk_{index + 1:03d}"
            
            # Construct the standardized row mapping
            row_dict = {
                "_id": chunk_id,
                "title": document_title,
                "text": chunk.text.strip()
            }
            
            data_rows.append(row_dict)
            
    # Convert the entire list of dictionaries into a table (DataFrame) in one shot
    df = pd.DataFrame(data_rows)
    print(f"Successfully created a DataFrame with {len(df)} rows and {len(df.columns)} columns.")
    
    return df


def export_to_parquet(df, output_filename):
    """
    Writes the pandas DataFrame to disk in the highly-compressed Parquet format.
    """
    print(f"\nExporting data to {output_filename}...")
    
    try:
        # Parquet is used instead of CSV because it preserves data types, compresses well,
        # and reads significantly faster, which is crucial for ML embedding tasks.
        # index=False ensures we don't save pandas' default arbitrary row numbers.
        df.to_parquet(output_filename, engine='pyarrow', index=False)
        print(f" Success! The Knowledge Base has been saved.")
        
    except Exception as e:
        print(f" Failed to export to Parquet. Error: {e}")