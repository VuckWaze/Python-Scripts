from brukerapi import brml_reader

# Path to your .brml file
brml_file = "path/to/your_file.brml"

# Folder to save the .xy files
output_folder = "path/to/output_folder/"

# Load the .brml file
data = brml_reader.read_file(brml_file)

# Loop through patterns in the file
for i, pattern in enumerate(data['patterns']):
    # Get the two-theta and intensity values
    x_values = pattern['x']  # Two-theta values
    y_values = pattern['y']  # Intensity values

    # Create the .xy file content
    xy_content = "\n".join(f"{x} {y}" for x, y in zip(x_values, y_values))

    # Define output filename
    output_file = f"{output_folder}pattern_{i + 1}.xy"

    # Save to .xy file
    with open(output_file, 'w') as f:
        f.write(xy_content)

    print(f"Exported pattern {i + 1} to {output_file}")
