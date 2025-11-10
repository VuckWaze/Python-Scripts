import os
from pathlib import Path
import shutil

def get_composition_from_cif(file):
    if Path(file).suffix != '.cif':
        raise ValueError('Target is not a .cif file.')
    
    with open(file) as f:
        for l in f:
            if '_chemical_formula_structural' in l:
                composition = l.split(maxsplit=1)[-1].strip("'\n")
    return composition

def rename_cif_with_composition(file):
    if 'EntryWithCollCode' not in Path(file).name:
        return
    old_name = Path(file).name
    new_name = get_composition_from_cif(file) + '_' + old_name.strip('EntryWithCollCode')
    Path(file).rename(new_name)
    return Path(new_name)

def move_cif_file_to_cif_folder(file):
    CIF_FOLDER = Path("F:/OneDrive - Stockholm University/Documents/.PhD/Quasicrystals/CIF Files")
    shutil.move(Path(file), CIF_FOLDER)
    return

if __name__ == '__main__':
    from sys import argv
    try:
        files = argv[1:]
    except:
        if Path(argv[1]).is_dir() and len(argv[1:] == 1):
            files = [file for file in os.listdir() if '.cif' in Path(file).name]
    for file in files:
        renamed_file = rename_cif_with_composition(file)
        move_cif_file_to_cif_folder(renamed_file)