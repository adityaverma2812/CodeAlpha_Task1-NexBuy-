from store.models import Product

products = [
    {
        "name": "Minimalist Leather Backpack",
        "price": 120.00,
        "description": "Crafted from premium full-grain leather, this minimalist backpack features a padded laptop sleeve, secure zippered compartments, and adjustable shoulder straps. Perfect for daily commutes or weekend getaways.",
        "category": "Apparel",
        "image_url": "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?q=80&w=600&auto=format&fit=crop"
    },
    {
        "name": "Mechanical Wireless Keyboard",
        "price": 89.99,
        "description": "Experience tactile typing bliss with this compact mechanical keyboard. Features hot-swappable red switches, customized RGB backlighting, and Bluetooth connectivity for up to 3 devices.",
        "category": "Tech",
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?q=80&w=600&auto=format&fit=crop"
    },
    {
        "name": "Active Noise Cancelling Headphones",
        "price": 199.99,
        "description": "Immerse yourself in pure sound. These over-ear headphones boast hybrid active noise cancellation, high-fidelity audio drivers, and up to 40 hours of battery life.",
        "category": "Tech",
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?q=80&w=600&auto=format&fit=crop"
    },
    {
        "name": "Stainless Steel Water Bottle",
        "price": 34.50,
        "description": "Double-walled vacuum insulated water bottle that keeps your drinks ice cold for 24 hours or piping hot for 12 hours. Sweat-free finish and leaks-proof cap.",
        "category": "Accessories",
        "image_url": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?q=80&w=600&auto=format&fit=crop"
    },
    {
        "name": "Smart Fitness Watch",
        "price": 149.00,
        "description": "Track your workouts, heart rate, sleep quality, and active stress levels. High-resolution color touchscreen with customizable watch faces and 7-day battery life.",
        "category": "Tech",
        "image_url": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?q=80&w=600&auto=format&fit=crop"
    },
    {
        "name": "Ergonomic Office Chair",
        "price": 249.99,
        "description": "Engineered for maximum comfort and support during long workdays. Features adjustable lumbar support, 3D armrests, mesh backrest for breathability, and tension tilt lock.",
        "category": "Furniture",
        "image_url": "https://images.unsplash.com/photo-1580481072645-022f9a6dbf27?q=80&w=600&auto=format&fit=crop"
    }
]

print("Starting seeding process...")
for p in products:
    obj, created = Product.objects.get_or_create(
        name=p["name"],
        defaults={
            "price": p["price"],
            "description": p["description"],
            "category": p["category"],
            "image_url": p["image_url"]
        }
    )
    if created:
        print(f"Created product: {obj.name}")
    else:
        print(f"Product already exists: {obj.name}")
print("Seeding finished successfully.")
