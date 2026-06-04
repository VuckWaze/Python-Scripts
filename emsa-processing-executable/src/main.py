import os
import pandas as pd
from tkinter import Tk, filedialog, simpledialog, messagebox
from emsa_tools import combine_emsa_files, save_dict_to_excel, is_valid_path

def main():
    # Hide the root Tkinter window
    root = Tk()
    root.withdraw()  # Hide the main window
    root.title("EMSA Data Combiner")
    # root.iconbitmap('icon.ico')  # Set the icon for the window
    while True:
        # Prompt user to select a directory
        output_filename = filedialog.asksaveasfilename(
            title="Save As",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            initialdir=r"E:\SEM Data\IT-800",
            initialfile="combined_emsa_data",
            )
        # Extract the directory path from the output filename
        directory_path = output_filename.rsplit('/', 1)[0] if output_filename else None
        
        # Check if the directory path is valid
        if not directory_path or not os.path.isdir(directory_path):
            messagebox.showerror("Error", "Invalid directory selected.")
            return
        
        # Check if the output filename is not empty
        if not output_filename:
            messagebox.showerror("Error", "Output filename cannot be empty.")
            return

        # Combine EMSA files and save to Excel
        try:
            data = combine_emsa_files(directory_path)
            save_dict_to_excel(data, output_filename, directory_path)
            # Prompt the user if they want to open the directory
            if messagebox.askyesno(title="Open folder",
                                message=f"Data successfully saved to {output_filename}. Do you want to open the directory?", 
                                default="no"
                                ):
                os.startfile(directory_path)
        except Exception as e:
            messagebox.showerror("Error", str(e))
        
        if messagebox.askyesno(
            title="Continue", 
            message="Do you want to combine more EMSA files?",
            default="no",
            ):
            continue
        else: 
            break
    root.destroy()  # Close the Tkinter window
    root.quit()  # Exit the Tkinter main loop
if __name__ == '__main__':
    main()