import os
import hashlib
import pathlib
import sys
import re
from collections import defaultdict

def get_file_hash(filepath):
    """Calculates the SHA-256 hash of a file."""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            # Read and update hash in chunks to handle large files
            while chunk := f.read(8192):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except OSError as e:
        print(f"Could not read {filepath}: {e}", file=sys.stderr)
        return None

def has_duplicate_pattern(filepath):
    """Check if filename contains '(n)' pattern before extension, where n is an integer."""
    stem = filepath.stem  # filename without extension
    # Match pattern like "filename (1)" or "filename (23)"
    return bool(re.search(r'\(\d+\)$', stem))

def find_duplicates(directory="."):
    """Finds duplicate files in a given directory."""
    
    # 1. First, group files by their size. This is a fast optimization.
    # Files with different sizes cannot be duplicates.
    files_by_size = defaultdict(list)
    p = pathlib.Path(directory)
    
    for file_path in p.glob('*'):
        # We only care about files, not directories
        if not file_path.is_file():
            continue
            
        try:
            size = file_path.stat().st_size
            # Ignore empty files
            if size > 0:
                files_by_size[size].append(file_path)
        except OSError as e:
            print(f"Could not stat {file_path}: {e}", file=sys.stderr)

    # 2. Now, for files of the same size, calculate their hashes.
    files_by_hash = defaultdict(list)
    for size, files in files_by_size.items():
        # If only one file has this size, it's unique (in this group)
        if len(files) < 2:
            continue
            
        for file_path in files:
            file_hash = get_file_hash(file_path)
            if file_hash:
                files_by_hash[file_hash].append(file_path)

    # 3. Create the final map of {keeper: [duplicate1, duplicate2, ...]}
    duplicates_map = {}
    for file_hash, hashed_files in files_by_hash.items():
        # If only one file has this hash, it's unique
        if len(hashed_files) < 2:
            continue
            
        # Sort files: prioritize keeping files WITHOUT the (n) pattern
        # Files with (n) pattern should be removed first
        sorted_files = sorted(hashed_files, key=lambda f: (has_duplicate_pattern(f), f.name))
        
        # The first file (without (n) pattern if any exist) is kept
        keeper, *dupes = sorted_files
        duplicates_map[keeper] = dupes
        
    return duplicates_map

def main():
    """Main function to find, report, and delete duplicates."""
    print("Scanning for duplicate files in the current directory...")
    
    duplicates = find_duplicates()
    
    if not duplicates:
        print("No duplicates found.")
        sys.exit()

    print("\n--- Found Duplicates ---")
    total_to_remove = 0
    for keeper, dupes in duplicates.items():
        print(f"\n[KEEPING]:  {keeper.name}")
        for dupe in dupes:
            print(f"  [REMOVING]: {dupe.name}")
        total_to_remove += len(dupes)

    print("\n------------------------")
    print(f"Total files to be removed: {total_to_remove}")
    
    # --- SAFETY CHECK ---
    # Ask for user confirmation before deleting anything.
    try:
        user_input = input("Proceed with deletion? (yes/no): ").strip().lower()
    except EOFError:
        user_input = "no" # Default to 'no' if input is piped or interrupted

    if user_input in ('yes', 'ye', 'y', 'yeah', 'yup'):
        print("\nDeleting files...")
        count = 0
        for dupes in duplicates.values():
            for dupe_path in dupes:
                try:
                    os.remove(dupe_path)
                    print(f"Removed: {dupe_path.name}")
                    count += 1
                except OSError as e:
                    print(f"Error removing {dupe_path.name}: {e}", file=sys.stderr)
        
        print(f"\nSuccessfully removed {count} files.")
    else:
        print("Operation cancelled. No files were deleted.")

if __name__ == "__main__":
    main()
 