from tensorflow.keras.preprocessing.image import ImageDataGenerator, img_to_array, load_img
import os, glob

# Folder containing white_chutney images
src_dir = "data/white_chutney"

# Data augmentation setup
datagen = ImageDataGenerator(
    rotation_range=15,
    zoom_range=0.1,
    brightness_range=[0.8, 1.2],
    horizontal_flip=True
)

# Apply augmentation
for img_path in glob.glob(f"{src_dir}/*.jpg") + glob.glob(f"{src_dir}/*.jpeg") + glob.glob(f"{src_dir}/*.png") + glob.glob(f"{src_dir}/*.webp"):
    img = load_img(img_path)
    x = img_to_array(img)
    x = x.reshape((1,) + x.shape)
    i = 0
    for batch in datagen.flow(
        x,
        batch_size=1,
        save_to_dir=src_dir,
        save_prefix="aug",
        save_format="jpeg"
    ):
        i += 1
        if i > 10:  # create 10 variations per image
            break

print("✅ Augmentation complete for white_chutney images!")
