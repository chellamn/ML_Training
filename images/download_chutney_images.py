import os
import requests

# Create folder
folder = "chutney_images"
os.makedirs(folder, exist_ok=True)

# Image URLs
image_urls = [
    # Coconut chutney
    "https://www.indianhealthyrecipes.com/wp-content/uploads/2014/05/coconut-chutney-recipe-500x500.jpg",
    "https://www.subbuskitchen.com/wp-content/uploads/2017/08/CoconutChutney_New.jpg",
    "https://www.sharmispassions.com/wp-content/uploads/2012/10/coconutchutney5.jpg",

    # Tomato chutney
    "https://www.indianhealthyrecipes.com/wp-content/uploads/2021/05/tomato-chutney-recipe.jpg",
    "https://www.yummytummyaarthi.com/wp-content/uploads/2014/05/1-6.jpg",
    "https://www.archanaskitchen.com/images/archanaskitchen/0-Affiliate-Articles/Spicy_Tomato_Chutney.jpg",

    # Onion chutney
    "https://www.indianhealthyrecipes.com/wp-content/uploads/2014/05/onion-chutney-recipe-500x500.jpg",
    "https://www.jeyashriskitchen.com/wp-content/uploads/2013/12/onion-chutney.jpg",
    "https://www.spiceupthecurry.com/wp-content/uploads/2020/07/onion-chutney-2.jpg",

    # Mint chutney
    "https://www.indianhealthyrecipes.com/wp-content/uploads/2014/05/mint-chutney-recipe.jpg",
    "https://www.spiceupthecurry.com/wp-content/uploads/2020/08/mint-chutney-1.jpg",
    "https://www.vegrecipesofindia.com/wp-content/uploads/2017/04/mint-chutney-recipe-1.jpg",

    # Peanut chutney
    "https://www.indianhealthyrecipes.com/wp-content/uploads/2021/05/peanut-chutney-recipe.jpg",
    "https://www.vegrecipesofindia.com/wp-content/uploads/2014/05/peanut-chutney-recipe-1.jpg",
    "https://www.sharmispassions.com/wp-content/uploads/2014/05/PeanutChutney3.jpg"
]

# Download images
for idx, url in enumerate(image_urls):
    try:
        img_data = requests.get(url).content
        file_path = os.path.join(folder, f"chutney_{idx+1}.jpg")
        with open(file_path, "wb") as f:
            f.write(img_data)
        print(f"[✓] Saved: {file_path}")
    except:
        print(f"[✗] Failed: {url}")

print("\n✅ Download Complete! Images saved in 'chutney_images' folder.")
