import pandas as pd 
import numpy as np
import os

PERIODIC_TABLE_ELEMENTS = [
    'H', 'He', 'Li', 'Be', 'B', 'C', 'N', 'O', 'F', 'Ne', 'Na', 'Mg', 'Al', 'Si', 'P', 'S', 'Cl', 'Ar', 
    'K', 'Ca', 'Sc', 'Ti', 'V', 'Cr', 'Mn', 'Fe', 'Co', 'Ni', 'Cu', 'Zn', 'Ga', 'Ge', 'As', 'Se', 'Br', 
    'Kr', 'Rb', 'Sr', 'Y', 'Zr', 'Nb', 'Mo', 'Tc', 'Ru', 'Rh', 'Pd', 'Ag', 'Cd', 'In', 'Sn', 'Sb', 'Te', 
    'I', 'Xe', 'Cs', 'Ba', 'La', 'Ce', 'Pr', 'Nd', 'Pm', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 
    'Yb', 'Lu', 'Hf', 'Ta', 'W', 'Re', 'Os', 'Ir', 'Pt', 'Au', 'Hg', 'Tl', 'Pb', 'Bi', 'Po', 'At', 'Rn', 
    'Fr', 'Ra', 'Ac', 'Th', 'Pa', 'U', 'Np', 'Pu', 'Am', 'Cm', 'Bk', 'Cf', 'Es', 'Fm', 'Md', 'No', 'Lr', 
    'Rf', 'Db', 'Sg', 'Bh', 'Hs', 'Mt', 'Ds', 'Rg', 'Cn', 'Fl', 'Lv', 'Ts', 'Og'
]

def get_filename_without_extension(file_path):
    """Extract the filename without extension from a given file path."""
    return os.path.splitext(os.path.basename(file_path))[0]

def parse_emsa_for_quantification_data(file_path):
    '''
    Parses the text table of an EDS point analysis stored in the EMSA file format.
    
    Returns dict with elements as keys and quantified atomic percent as values.
    '''
    elements = []
    amounts = []

    try:
        with open(file_path, 'r') as file:
            for line in file:
                if "QUALELEM" in line:
                    elements = line.split(':')[-1].strip().split(',')
                elif "QUANTATOM" in line:
                    amounts = line.split(':')[-1].strip().split(',')
                    break  # Stop reading after finding the quantification data
    except Exception as e:
        raise ValueError(f"Error reading {file_path}: {e}")

    if not elements or not amounts:
        raise ValueError(f"Missing quantification data in file: {file_path}")

    # Convert values: remove 'nd' and ensure valid floats
    quant_data = {}
    for elem, amt in zip(elements, amounts):
        amt = amt.strip()  # Clean up whitespace
        if amt.lower() == "nd" or amt == "-":
            continue  # Skip "not detected" values
        try:
            quant_data[elem] = float(amt)  # Convert valid numbers
        except ValueError:
            print(f"Warning: Unexpected value '{amt}' for element {elem} in {file_path}. Skipping.")

    return quant_data



def combine_emsa_files(path, keys=None):
    """
    Read all emsa files in a directory and return a dict containing all of  
    the quantification data. 
    """
    emsa_files = [f for f in os.listdir(path) if os.path.splitext(f)[1].lower() == '.emsa']

    if not emsa_files:
        raise FileNotFoundError(f"No .emsa files found in the directory: {path}")
    
    combined_data  = None
    all_data = []  # List to store individual file data as dictionaries
    all_elements = set()  # Collect all unique elements across files

    # Iterate over each file and extract quantification data
    for f in emsa_files:
        full_file_path = os.path.join(path, f)
        if not os.path.isfile(full_file_path):
            raise FileNotFoundError(f"File not found: {full_file_path}")
        
        quant_data = parse_emsa_for_quantification_data(full_file_path)
        all_data.append(quant_data)
        all_elements.update(quant_data.keys())


    if keys is not None:
        all_elements.intersection_update(keys)
    else:
        keys = list(all_elements)

            # combined_data = {k: [] for k in keys}
        # else:
            # if quant_data.keys() != keys:
            #     user_input = input(f"Warning: Elements mismatched in {f}. Do you want to drop the missing elements? (y/n): ").strip().lower()

            #     if user_input in ('y', 'ye', 'yes'):
            #         # Identify missing keys in either dictionary and remove them
            #         common_keys = set(quant_data.keys()).intersection(set(keys))
                    
            #         print(f"Warning: Elements mismatched. Dropped missing elements in {f}.")
            #         # Drop keys that aren't common to both
            #         keys = list(common_keys)
            #         combined_data = {k: combined_data[k] for k in keys}  # Remove uncommon keys from combined_data
            #         quant_data = {k: quant_data[k] for k in keys}        # Remove uncommon keys from current quant_data
                    
            #         print(f"Warning: Elements mismatched. Dropped missing elements in {f}.")
            #     elif user_input in ('n','no'):
            #         raise KeyError(f'The elements are mismatched in {f}.')
            #     else:
            #         raise ValueError('Invalid input! Please answer with "y" or "n".')

        # quant_data_keys = set(quant_data.keys())
        # common_keys = quant_data_keys & set(keys)
    normalized_data = [{k: quant_data.get(k, np.nan) for k in keys} for quant_data in all_data]
    
    # for k in common_keys:
    #     combined_data[k].append(quant_data[k])
        
    df = pd.DataFrame(normalized_data, dtype=float)
    df = df.div(df.sum(axis=1), axis=0)
    return df



def save_dict_to_excel(data_dict, output_filename, output_directory=None):
    """
    Save the dictionary data to an Excel file.
    
    If output_directory is specified, the file is saved there; otherwise, 
    it is saved in the current directory.
    """
    df = pd.DataFrame(data_dict, dtype=float)
    if output_directory is not None:
        output_path = os.path.join(output_directory, output_filename)
    else:
        output_path = output_filename

    try:
        df.to_excel(output_path, index=False)
    except Exception as e:
        raise IOError(f"Error saving file {output_path}: {e}")

    

def is_valid_path(path):
    """
    Checks if a given path is valid.
    
    Returns True if the path exists, False otherwise.
    Raises a ValueError if the path contains invalid characters.
    """
    invalid_chars = '<>"|?*'
    if any(char in path for char in invalid_chars):
        raise ValueError(f"Path contains invalid characters: {invalid_chars}")
    
    return os.path.exists(path)


