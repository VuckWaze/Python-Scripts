import sys
import argparse
import os
import re


def convert_probe_current(input_file, overwrite=False):
    with open(input_file, 'r') as file:
        lines = file.readlines()

    # Find the probe current line and convert it
    for i, line in enumerate(lines):
        if line.startswith("#PROBECUR"):
            # Extract the scientific notation value
            current_value = float(re.search(r"[-+]?\d*\.?\d+[eE][-+]?\d+", line).group())
            # Convert directly to nA
            current_nA = current_value * 1e9
            # Replace the line with the converted value
            lines[i] = f"#PROBECUR    : {current_nA:.6f} nA\n"
            print(f"Converted probe current: {current_nA:.6f} nA")
            break

    # Save the updated file
    input_file = input_file.replace('.emsa', '_converted.emsa') if not overwrite else input_file
    with open(input_file, 'w') as file:
        file.writelines(lines)

    print(f"File saved as: {input_file}")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert probe current in .emsa files to nA.")
    parser.add_argument('input_file', type=str, help='Path to the .emsa file to convert')
    parser.add_argument("-o", '--overwrite', action='store_true', help='Overwrite the existing file instead of creating a new one')
    args = parser.parse_args()

    input_file = args.input_file
    base, ext = os.path.splitext(input_file)
    
    if ext.lower() != '.emsa':
        print("Error: The input file must be a .emsa file.")
        sys.exit(1)
    
    else:
        output_file = f"{base}_converted{ext}"

    if not os.path.exists(input_file):
        print(f"Error: The file {input_file} does not exist.")
        sys.exit(1)

    convert_probe_current(input_file, overwrite=args.overwrite)