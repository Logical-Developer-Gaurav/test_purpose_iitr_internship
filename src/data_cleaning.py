import re

def filter_chunk_noise(all_document_chunks):
    """
    Takes a dictionary of raw document chunks, scrubs generalized PDF boilerplate 
    (TOC dots, standalone page numbers, formatting artifacts), and filters out 
    noise using semantic thresholds.
    """
    print("\nStarting generalized noise filtering process...")
    
    filtered_document_chunks = {}
    total_chunks_before = 0
    total_chunks_after = 0

    # Define generalized patterns for common PDF noise that takes up an entire chunk
    general_patterns = [
        r'^\s*(?:Page|Pg\.?)\s*\d+\s*(?:of\s*\d+)?\s*$',  # Matches "Page 4", "Page 4 of 15"
        r'^\s*\d+\s*$',                                   # Matches standalone digits (e.g., stray page numbers)
        r'^\s*table of contents\s*$'                      # Matches standalone "table of contents"
    ]
    chunk_drop_regex = re.compile('|'.join(general_patterns), re.IGNORECASE)

    for filename, chunks in all_document_chunks.items():   
        valid_chunks = []
        total_chunks_before += len(chunks)

        for chunk in chunks:
            text = chunk.text.strip()

            # -----------------------------------------
            # NEW STEP: Block-Level TOC Detection
            # -----------------------------------------
            # If a single chunk contains 2 or more distinct long dotted lines(greater than 10 dots consecutively), 
            # it is a combined Table of Contents block. Drop it immediately.
            if len(re.findall(r'\.{10,}', text)) >= 2:                     
                continue
            
            # -----------------------------------------
            # STEP 1: Scrub intra-chunk formatting noise
            # -----------------------------------------
            
            # Target TOC artifacts: Replace 3 or more consecutive dots anywhere in the text
            text = re.sub(r'\.{3,}', ' ', text)
            
            # Target common underscore lines (often used for separation or forms)
            text = re.sub(r'_{3,}', ' ', text)
            
            # Clean up residual excessive whitespace left by the replacements above
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Update the chunk with the scrubbed text
            chunk.text = text
            
            # -----------------------------------------
            # STEP 2: Evaluate if the entire chunk should be dropped
            # -----------------------------------------
            
            # Drop the chunk entirely if it's just a page number or matched boilerplate
            if chunk_drop_regex.match(text):
                continue
            
            # Evaluate semantic weight: fragments that are too short offer no value to an LLM , reomve it if it has less than 10 characters    
            if len(text) < 10:
                continue
                
            # A chunk should contain at least a few words to be structurally meaningful   
            if len(text.split()) < 5:
                continue

            # If it survives all checks, it's valid data
            valid_chunks.append(chunk)
            
        filtered_document_chunks[filename] = valid_chunks
        total_chunks_after += len(valid_chunks)
        print(f" - {filename}: Kept {len(valid_chunks)} valid chunks (removed {len(chunks) - len(valid_chunks)}).")

    print(f"\nFiltering complete. Total chunks reduced from {total_chunks_before} to {total_chunks_after}.")
    return filtered_document_chunks