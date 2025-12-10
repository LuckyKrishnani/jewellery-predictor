import os
import pandas as pd
from pathlib import Path

# Path to the images directory
images_dir = Path('jewel_weight_predictor/data/checkpoints/images_datset')

# List to hold data
data = []

# Iterate through all files in the directory
for filename in os.listdir(images_dir):
    if filename.endswith('.jpg'):
        # Extract weight from filename (remove .jpg)
        weight_str = filename[:-4]  # Remove .jpg extension
        try:
            weight = float(weight_str)
            # Create relative path
            image_path = f"data/checkpoints/images_datset/{filename}"
            data.append({'image_path': image_path, 'weight': weight})
        except ValueError:
            print(f"Skipping file {filename}: invalid weight format")

# Create DataFrame
df = pd.DataFrame(data)

# Save to CSV
df.to_csv('data/dataset.csv', index=False)

print(f"Created dataset.csv with {len(df)} entries")
print(df.head())
