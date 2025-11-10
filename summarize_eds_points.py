import pandas as pd 
import numpy as np
import os
import re


get_fn = lambda f : os.path.splitext(os.path.basename(f))[0]

def parse_sem_table(file):
    '''
    Parses the text table of the EDS point analysis as it is output by the TM3000 tabletop SEM.
    
    Returns a pandas DataFrame object with the columns
    '''
    columns = list("El,AN,Series,unn. C [wt.%],norm. C [wt.%],Atom. C [at.%],Error [%]".split(','))


    with open(file) as f:
        text_data = []
        for i, line in enumerate(f.readlines()):
            if i < 5:
                continue
            if ''.join(set(line.strip('\n'))) == '-': 
                break
            else:
                if ',' in line: 
                    line = line.replace(',','.')
                text_data.append(list(line.strip("\n").split()))

    # [print(row) for row in text_data]

    df = pd.DataFrame(data=text_data, columns=columns)
    
    return df

def concat_sem_files_to_df(path):
    """
    Take a directory, list the files, read files and create SEM dataframes,
    return dict with filenames as keys and values as dataframes. 
    """
    files = [f for f in os.listdir(path) if os.path.splitext(f)[1] == '.txt' and "Point" in f]
    dfs = {f.split('.')[0]: parse_sem_table(f'{path}\\{f}') for f in files}
    return dfs

def summarize_eds_tables(dfs: dict):
    """
    Combines a set of dfs (dict with filenames for keys, dfs for values) and
    returns a new dataframe with the elements as columns and a row for each file.
    """

    keys = list(dfs.keys())
    if len(keys) < 1:
        raise ValueError("The folder is empty")
    df = dfs[keys[0]]
    elements = df['El'].to_list()

    atom_percent_column = apc = 'Atom. C [at.%]'
    atom_std_err_column = err = 'Error [%]'
    
    # Creates a function that dataframifies a dict where each key is an element and each value is a slice
    # from a concatenated dataframe set, returning a new datafram where the values from the column 'col' 
    # are use for each of the elements in elems. The elements are extracted from the column 'El' in an
    # arbitrary EDS table from the set of tables. All EDS data files in a folder should have the same
    # list of elements for this to function properly. 

    table_from_col = lambda df, elems, col : pd.DataFrame({f'{e}': pd.concat(df)[col][:,i] for (i, e) in enumerate(elems)})

    # Next, create such a table from the input dataframe dict and convert the dtypes to floats from objects 
    # (due to text data being imported.)
    
    atom_df = table_from_col(dfs, elements, apc).astype(float)
    
    # Add a row with the mean and standard devation for these data
    atom_df.loc['Mean'] = atom_df.mean()
    atom_df.loc['Std. Err.'] = atom_df.std()
    
    # Touch up the columns by adding (at.%) to each column label
    new_cols = [f'{c} (at.%)' for c in atom_df.columns]

    atom_df.columns = new_cols
    
    return atom_df.round(2)

if __name__ == '__main__':
    import argparse
    from pathlib import Path
    import os
    import re

    parser = argparse.ArgumentParser()
    parser.add_argument('-d', '--directory', help='Directory containing the SEM EDS text files that you wish to consolidate.')
    parser.add_argument('-x', '--overwrite', help='Overwrite', action='store_true')
    args = parser.parse_args()

    if args.directory is None:
        wd = os.curdir
    else:
        wd = args.directory

    try:
        dfs = concat_sem_files_to_df(wd)
        atom_df = summarize_eds_tables(dfs)
    except Exception as e:
        raise RuntimeError(f"Error in current directory.\n{args.directory}") from e

    excel_file = f'{wd}\\All.xlsx'
    md_file = f'{wd}\\All.md'
    # print(atom_df)

    if (Path(excel_file).is_file() or Path(md_file).is_file()) and not args.overwrite:
        yesno = input(f"\nFile already exists. {excel_file} or {md_file} \nOverwrite? (Y/N):\n")
    else:
        yesno = 'y'

    if (yesno.lower() in ('y','ye','yes')) or args.overwrite: 
        print(f'Saving files to {wd}')
        atom_df.to_excel(excel_file)
        atom_df.to_markdown(md_file)