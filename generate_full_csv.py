import os
import csv
import json

# === Folder Paths ===
data_dir = "C:/Users/chell/Downloads/ML_CDG/data"
multi_dir = "C:/Users/chell/Downloads/ML_CDG/images/multilabel_data"

output_csv = "C:/Users/chell/Downloads/ML_CDG/multilabel_labels.csv"
output_json = "C:/Users/chell/Downloads/ML_CDG/multi_class_names.json"

# === Helper ===
def get_label_from_path(path):
    parts = path.replace("\\", "/").split("/")
    folder_name = parts[-2].lower()
    if "_" in folder_name:
        return ",".join(folder_name.split("_"))
    else:
        return folder_name

# === Generate CSV ===
def generate_csv():
    all_labels = set()
    total = 0

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        writer.writerow(["image_path", "labels"])

        # 1️⃣ Single-dish images
        for root, dirs, files in os.walk(data_dir):
            for file in files:
                if file.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    full_path = os.path.join(root, file).replace("\\", "/")
                    label = get_label_from_path(full_path)
                    writer.writerow([full_path, f"\"{label}\""])
                    all_labels.add(label)
                    total += 1

        # 2️⃣ Multi-dish images
        for root, dirs, files in os.walk(multi_dir):
            for file in files:
                if file.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                    full_path = os.path.join(root, file).replace("\\", "/")
                    label = get_label_from_path(full_path)
                    writer.writerow([full_path, f"\"{label}\""])
                    for lbl in label.split(","):
                        all_labels.add(lbl.strip())
                    total += 1

    # Save all unique class names
    all_labels = sorted(list(all_labels))
    with open(output_json, "w", encoding="utf-8") as jf:
        json.dump(all_labels, jf, indent=2)

    print(f"✅ multilabel_labels.csv successfully generated with {total} image entries!")
    print(f"📄 CSV saved at: {output_csv}")
    print(f"✅ multi_class_names.json generated with {len(all_labels)} unique labels:")
    print(all_labels)
    print(f"📄 JSON saved at: {output_json}")

# === Run ===
if __name__ == "__main__":
    generate_csv()
