import re

def filter_chunk_noise(all_document_chunks):
    """
    Takes the dictionary of raw document chunks and filters out noise
    (short strings, page numbers, Table of Contents) using RegEx rules.
    """
    print("\nStarting noise filtering process...")
    
    # Dictionary to store the cleaned chunks
    filtered_document_chunks = {}
    
    # Counters to track how much noise was removed for logging purposes
    total_chunks_before = 0
    total_chunks_after = 0

    # Iterate over every document and its associated list of chunks
    for filename, chunks in all_document_chunks.items():
        valid_chunks = []
        total_chunks_before += len(chunks)

        for chunk in chunks:
            # Extract the raw text and remove any leading/trailing whitespace or newlines
            text = chunk.text.strip()
            
            # RULE 1: Length Check
            # Search engines don't benefit from extremely short strings (e.g., standalone letters)
            if len(text) < 10:
                continue
                
            # RULE 2: Page Number Filter
            # ^(page\s*)?\d+$ matches exact strings like "12", "page 12", "Page   4"
            # ^ asserts start of string, $ asserts end of string, \d+ matches 1 or more digits
            if re.match(r'^(page\s*)?\d+$', text, re.IGNORECASE):
                continue
                
            # RULE 3: Table of Contents Filter
            # Checks for the exact phrase "table of contents" 
            # OR uses RegEx to match dotted lines ending in numbers (e.g., "Introduction ........ 4")
            # \.{4,} matches 4 or more consecutive dots
            if text.lower() == "table of contents" or re.search(r'\.{4,}\s*\d+$', text):
                continue

            # If the text does not trigger any 'continue' statements, it is valid data.
            valid_chunks.append(chunk)
            
        # Store the surviving chunks back under their filename
        filtered_document_chunks[filename] = valid_chunks
        total_chunks_after += len(valid_chunks)
        print(f" - {filename}: Kept {len(valid_chunks)} valid chunks (removed {len(chunks) - len(valid_chunks)}).")

    print(f"\nFiltering complete. Total chunks reduced from {total_chunks_before} to {total_chunks_after}.")
    return filtered_document_chunks