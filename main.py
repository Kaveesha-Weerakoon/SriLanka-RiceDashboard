import rasterio
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import glob, os, json

output_dir = "outputs"
os.makedirs(output_dir, exist_ok=True)

# ------------------------------
# Compute rice metrics
# ------------------------------
def compute_rice_metrics(file_path, total_area=65610):
    with rasterio.open(file_path) as src:
        data = src.read(1)
        pixel_area_km2 = (30 * 30) / 1e6  # Each pixel = 30m x 30m
        rice_area = np.sum(data == 1) * pixel_area_km2
        rice_percent = rice_area / total_area if total_area > 0 else 0
        return rice_area, rice_percent

metrics = []
folders = ["SriLanka/yala"]

# ------------------------------
# Paddy colormap 🌾
# 0 → white, 0.1 → brown, 1 → green
# ------------------------------
import matplotlib.colors as mcolors
paddy_colors = [
    (1.0, 1.0, 1.0),  # 0 → white
    (0.6, 1.0, 0.6),  # 0.1 → light green
    (0.0, 0.4, 0.0)   # 1 → dark green
]
paddy_cmap = mcolors.LinearSegmentedColormap.from_list("paddy", paddy_colors, N=256)

for folder in folders:
    season = os.path.basename(folder).lower()
    for file in sorted(glob.glob(f"{folder}/*.tif")):
        filename = os.path.basename(file)
        parts = filename.split("-")
        year = int(parts[4])

        rice_area, rice_percent = compute_rice_metrics(file, total_area=65610)

        # Open raster
        with rasterio.open(file) as src:
            band = src.read(1)

        # Normalize for visualization
        band_min, band_max = band.min(), band.max()
        band_norm = (band - band_min) / (band_max - band_min + 1e-10)

        # Mask very low values (<0.1) as 0 for proper white display
        band_masked = np.where(band_norm < 0.1, 0, band_norm)

        # Save figure with consistent path
        img_filename = f"{season}_{year}.png"
        img_path = os.path.join(output_dir, img_filename)
        plt.figure(figsize=(6, 6))
        plt.imshow(band_masked, cmap=paddy_cmap)
        plt.colorbar(label="Paddy Growth Intensity")
        plt.title(f"{season.capitalize()} {year}")
        plt.savefig(img_path)
        plt.close()

        # Append metrics with normalized path
        metrics.append({
            "season": season,
            "year": year,
            "rice_area": rice_area,
            "rice_percent": rice_percent,
            "image": f"{output_dir}/{img_filename}"  # always use /
        })

# Save JSON
with open(os.path.join(output_dir, "results.json"), "w") as f:
    json.dump(metrics, f, indent=4)

print("✅ Saved results.json and PNGs in", output_dir)
