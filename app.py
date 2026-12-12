
from flask import Flask, render_template, request, send_from_directory
import pandas as pd
import requests
from pathlib import Path

# ==========================================
# 1. INITIALIZE FLASK APPLICATION
# ==========================================

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
PICTURE_FOLDER = BASE_DIR / "Online_Pictures"
PICTURE_FOLDER.mkdir(exist_ok=True)

# ==========================================
# 2. PRODUCT INFORMATION
# ==========================================

products = [
    {
        "Product_Name": "HP Laptop",
        "Product_Price": 500,
        "Commission_Fee": 50.0,
        "Total_Price": 550.0,
        "Rating": 4.5,
        "Retailer_Name": "Amazon",
        "Retailer_Email": "Not publicly available",
        "Product_picture_name": "hp_laptop.png",
        "image_url": "https://placehold.co/400x300/png?text=HP+Laptop"
    },
    {
        "Product_Name": "Dell Laptop",
        "Product_Price": 700,
        "Commission_Fee": 70.0,
        "Total_Price": 770.0,
        "Rating": 4.3,
        "Retailer_Name": "Amazon",
        "Retailer_Email": "Not publicly available",
        "Product_picture_name": "dell_laptop.png",
        "image_url": "https://placehold.co/400x300/png?text=Dell+Laptop"
    },
    {
        "Product_Name": "Lenovo Laptop",
        "Product_Price": 600,
        "Commission_Fee": 60.0,
        "Total_Price": 660.0,
        "Rating": 4.7,
        "Retailer_Name": "Amazon",
        "Retailer_Email": "Not publicly available",
        "Product_picture_name": "lenovo_laptop.png",
        "image_url": "https://placehold.co/400x300/png?text=Lenovo+Laptop"
    }
]

# ==========================================
# 3. CALCULATE COMMISSION AND TOTAL PRICE
# ==========================================

for product in products:

    product["Commission_Fee"] = product["Product_Price"] * 0.10

    product["Total_Price"] = (
        product["Product_Price"] + product["Commission_Fee"]
    )

# ==========================================
# 4. DOWNLOAD PRODUCT PICTURES
# ==========================================

def download_product_pictures():

    for product in products:

        picture_name = product["Product_picture_name"]
        image_path = PICTURE_FOLDER / picture_name

        # Avoid downloading the same image again
        if image_path.exists():
            print(picture_name, "already exists.")
            continue

        try:
            response = requests.get(
                product["image_url"],
                timeout=30
            )

            response.raise_for_status()

            with open(image_path, "wb") as file:
                file.write(response.content)

            print(picture_name, "downloaded successfully!")

        except requests.exceptions.RequestException as error:
            print("Picture download failed:", picture_name, error)


# ==========================================
# 5. EXPORT PRODUCTS TO EXCEL
# ==========================================

def export_to_excel():

    # Remove image URLs from the Excel data
    excel_products = []

    for product in products:

        excel_product = product.copy()
        excel_product.pop("image_url", None)

        excel_products.append(excel_product)

    df = pd.DataFrame(excel_products)

    # Select the required Excel columns
    df = df[
        [
            "Product_Name",
            "Product_Price",
            "Commission_Fee",
            "Total_Price",
            "Rating",
            "Retailer_Name",
            "Retailer_Email",
            "Product_picture_name"
        ]
    ]

    desktop = Path.home() / "Desktop"

    if not desktop.exists():
        desktop = Path.home()

    file_path = desktop / "Marthe_Uwizeyimana_24rp09840.xlsx"

    try:
        df.to_excel(file_path, index=False)

        print("\nExcel file saved successfully!")
        print("File location:", file_path)

    except Exception as error:
        print("Excel export failed:", error)


# ==========================================
# 6. DISPLAY PRODUCT PICTURES IN FLASK
# ==========================================

@app.route("/pictures/<filename>")
def product_picture(filename):

    return send_from_directory(PICTURE_FOLDER, filename)


# ==========================================
# 7. HOME PAGE AND PRODUCT SEARCH
# ==========================================

@app.route("/", methods=["GET", "POST"])
def home():

    search_query = ""
    search_results = []

    if request.method == "POST":

        search_query = request.form.get("product", "").strip()

        if search_query:

            for product in products:

                if search_query.lower() in product["Product_Name"].lower():

                    search_results.append(product)

    return render_template(
        "index.html",
        products=search_results,
        search_query=search_query
    )


# ==========================================
# 8. RUN THE APPLICATION
# ==========================================

if __name__ == "__main__":

    print("\n================================")
    print("CLICK LTD ONLINE SHOPPING SYSTEM")
    print("================================\n")

    # Download pictures
    download_product_pictures()

    # Export Excel file
    export_to_excel()

    # Print product information
    for product in products:

        print("\n----------------------")
        print("Product Name:", product["Product_Name"])
        print("Product Price:", product["Product_Price"])
        print("Commission Fee:", product["Commission_Fee"])
        print("Total Price:", product["Total_Price"])
        print("Rating:", product["Rating"])
        print("Retailer:", product["Retailer_Name"])
        print("Retailer Email:", product["Retailer_Email"])

    print("\nStarting Flask website...")

    app.run(debug=True)
