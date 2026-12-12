import hashlib
import re

from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.menu.dish_photos import dish_photo_path
from apps.menu.models import Category, Dish, Restaurant

NEW_BENGALI_RESTAURANTS = (
    "Kolkata Kitchen",
    "Bengal Thali House",
    "Sonar Bangla Dining",
    "Hooghly Heritage",
    "Padma Plate",
)

# restaurant: (cuisine, [(dish, price, is_veg, category), ...])
DATA = {
    "Spice Route": (
        "Indian",
        [
            ("Chicken Biryani", 249, False, "Biryani"),
            ("Veg Biryani", 199, True, "Biryani"),
            ("Paneer Butter Masala", 219, True, "Curries"),
            ("Butter Naan", 45, True, "Breads"),
        ],
    ),
    "Pizza Corner": (
        "Italian",
        [
            ("Margherita Pizza", 249, True, "Pizza"),
            ("Pepperoni Pizza", 329, False, "Pizza"),
            ("Garlic Bread", 119, True, "Sides"),
            ("Penne Arrabbiata", 229, True, "Pasta"),
        ],
    ),
    "Wok & Roll": (
        "Chinese",
        [
            ("Veg Hakka Noodles", 169, True, "Noodles"),
            ("Chicken Fried Rice", 189, False, "Rice"),
            ("Chilli Paneer", 199, True, "Starters"),
            ("Spring Rolls", 129, True, "Starters"),
        ],
    ),
    "Bengal Bites": (
        "Bengali",
        [
            ("Kosha Mangsho", 299, False, "Bengali Mains"),
            ("Shorshe Ilish", 349, False, "Bengali Fish"),
            ("Luchi Alur Dom", 159, True, "Breads"),
        ],
    ),
    "Kolkata Kitchen": (
        "Bengali",
        [
            ("Kolkata Chicken Biryani", 289, False, "Biryani"),
            ("Macher Jhol", 259, False, "Bengali Fish"),
            ("Doi Katla", 279, False, "Bengali Fish"),
            ("Bengali Mughlai Paratha", 219, False, "Breads"),
            ("Kathi Roll", 189, False, "Wraps"),
            ("Ghugni Chaat", 99, True, "Snacks"),
            ("Aloo Kabli", 89, True, "Snacks"),
            ("Dimer Devil", 129, False, "Starters"),
            ("Nolen Gur Payesh", 119, True, "Indian Sweets"),
            ("Chhanar Kofta", 229, True, "Bengali Mains"),
        ],
    ),
    "Bengal Thali House": (
        "Bengali",
        [
            ("Rui Macher Jhol", 269, False, "Bengali Fish"),
            ("Pabda Shorshe", 299, False, "Bengali Fish"),
            ("Ilish Paturi", 379, False, "Bengali Fish"),
            ("Muri Ghonto", 199, False, "Bengali Mains"),
            ("Lau Chingri", 229, False, "Bengali Mains"),
            ("Aloo Potol Dalna", 179, True, "Bengali Mains"),
            ("Radha Ballavi", 119, True, "Breads"),
            ("Chhanar Payesh", 129, True, "Indian Sweets"),
            ("Shukto with Bori", 169, True, "Bengali Mains"),
            ("Posto Bora", 139, True, "Snacks"),
        ],
    ),
    "Sonar Bangla Dining": (
        "Bengali",
        [
            ("Bhetki Macher Paturi", 329, False, "Bengali Fish"),
            ("Chitol Peti Kalia", 349, False, "Bengali Fish"),
            ("Katla Kalia", 289, False, "Bengali Fish"),
            ("Chicken Dak Bungalow", 299, False, "Bengali Mains"),
            ("Mutton Rezala", 329, False, "Bengali Mains"),
            ("Dimer Dalna", 159, True, "Bengali Mains"),
            ("Koraishutir Kochuri", 139, True, "Breads"),
            ("Mocha Chingri", 269, False, "Bengali Mains"),
            ("Jhal Muri", 79, True, "Snacks"),
            ("Chhanar Jilipi", 129, True, "Indian Sweets"),
        ],
    ),
    "Hooghly Heritage": (
        "Bengali",
        [
            ("Pui Shaak Chingri", 239, False, "Bengali Mains"),
            ("Kochu Pata Chingri", 259, False, "Bengali Mains"),
            ("Shorshe Bata Pomfret", 359, False, "Bengali Fish"),
            ("Ilish Bhaja", 389, False, "Bengali Fish"),
            ("Bhetki Fish Fry", 299, False, "Bengali Fish"),
            ("Mochar Chop", 119, True, "Snacks"),
            ("Dhoka Dalna with Aloo", 189, True, "Bengali Mains"),
            ("Cholar Dal with Coconut", 149, True, "Bengali Mains"),
            ("Joynagarer Moa", 89, True, "Indian Sweets"),
            ("Langcha", 99, True, "Indian Sweets"),
        ],
    ),
    "Padma Plate": (
        "Bengali",
        [
            ("Bengali Chicken Chaap", 299, False, "Bengali Mains"),
            ("Bhetki Kalia", 319, False, "Bengali Fish"),
            ("Phulkopir Roast", 179, True, "Bengali Mains"),
            ("Enchorer Kofta", 209, True, "Bengali Mains"),
            ("Bengali Egg Curry", 169, False, "Bengali Mains"),
            ("Keema Kochuri", 189, False, "Breads"),
            ("Fulkopir Singara", 89, True, "Snacks"),
            ("Bhetki Cutlet", 229, False, "Starters"),
            ("Narkel Naru", 69, True, "Indian Sweets"),
            ("Ras Bora", 99, True, "Indian Sweets"),
        ],
    ),
    "Curry Leaf": (
        "South Indian",
        [
            ("Masala Dosa", 159, True, "Dosa"),
            ("Idli Sambar", 99, True, "Breakfast"),
            ("Chicken Chettinad", 279, False, "Curries"),
        ],
    ),
    "Tandoori Trails": (
        "North Indian",
        [
            ("Tandoori Chicken", 329, False, "Tandoori"),
            ("Dal Makhani", 219, True, "Curries"),
            ("Garlic Naan", 59, True, "Breads"),
        ],
    ),
    "Sushi Harbor": (
        "Japanese",
        [
            ("California Roll", 299, False, "Sushi"),
            ("Avocado Cucumber Roll", 249, True, "Sushi"),
        ],
    ),
    "Pasta Piazza": (
        "Italian",
        [
            ("Fettuccine Alfredo", 269, True, "Pasta"),
            ("Pesto Penne", 249, True, "Pasta"),
        ],
    ),
    "Burger Barn": (
        "American",
        [
            ("Classic Cheeseburger", 229, False, "Burgers"),
            ("Crispy Chicken Burger", 249, False, "Burgers"),
        ],
    ),
    "Taco Fiesta": (
        "Mexican",
        [
            ("Veggie Tacos", 189, True, "Tacos"),
            ("Chicken Burrito", 269, False, "Burritos"),
        ],
    ),
    "Thai Orchid": (
        "Thai",
        [
            ("Pad Thai", 249, True, "Noodles"),
            ("Thai Green Curry", 279, True, "Curries"),
        ],
    ),
    "Kebab Junction": (
        "Middle Eastern",
        [
            ("Seekh Kebab", 279, False, "Kebabs"),
            ("Hummus Pita", 179, True, "Sides"),
        ],
    ),
    "Dosa District": (
        "South Indian",
        [
            ("Mysore Masala Dosa", 189, True, "Dosa"),
            ("Medu Vada", 99, True, "Snacks"),
        ],
    ),
    "Sweet Cravings": (
        "Desserts",
        [
            ("Chocolate Brownie", 149, True, "Desserts"),
            ("Gulab Jamun", 89, True, "Indian Sweets"),
        ],
    ),
    "Green Bowl": (
        "Healthy",
        [
            ("Avocado Grain Bowl", 289, True, "Bowls"),
            ("Quinoa Salad", 249, True, "Salads"),
        ],
    ),
    "Seafood Shack": (
        "Seafood",
        [
            ("Fish and Chips", 329, False, "Seafood"),
            ("Prawn Curry", 349, False, "Curries"),
            ("Grilled Salmon", 399, False, "Seafood"),
        ],
    ),
    "Momo House": (
        "Nepalese",
        [
            ("Veg Steamed Momos", 139, True, "Momos"),
            ("Chicken Momos", 169, False, "Momos"),
        ],
    ),
    "Cafe Mosaic": (
        "Cafe",
        [
            ("Cappuccino", 129, True, "Coffee"),
            ("Club Sandwich", 199, False, "Sandwiches"),
        ],
    ),
    "Shawarma Station": (
        "Middle Eastern",
        [
            ("Chicken Shawarma", 229, False, "Wraps"),
            ("Falafel Wrap", 189, True, "Wraps"),
        ],
    ),
    "The Breakfast Club": (
        "Continental",
        [
            ("Pancake Stack", 199, True, "Breakfast"),
            ("Shakshuka", 229, True, "Breakfast"),
        ],
    ),
}

ADDITIONAL_RESTAURANTS_BY_CUISINE = {
    "American": [
        "Liberty Grill",
        "Route 66 Smokehouse",
        "Brooklyn Burger Lab",
        "Texas Firehouse Kitchen",
        "Pacific Coast Diner",
        "Southern Comfort BBQ",
        "Blue Ribbon American Grill",
    ],
    "Bengali": [
        "Banglar Rannaghor",
        "Sonali Bengal Kitchen",
        "Kolkata Machh Ghar",
        "Shorshe and Spice",
        "Bengal Bhuri Bhoj",
        "Padma Heritage Kitchen",
        "Roshogolla and Ranna",
    ],
    "Cafe": [
        "Brew and Bean Cafe",
        "Morning Mug Cafe",
        "Urban Grind Cafe",
        "The Corner Cup",
        "Bean Street Bistro",
        "Roast and Toast Cafe",
        "Coffee Canvas",
    ],
    "Chinese": [
        "Jade Dragon Kitchen",
        "Red Lantern Wok",
        "Golden Lotus Chinese",
        "Dragon Pearl House",
        "Shanghai Street Kitchen",
        "Sichuan Pepper Table",
        "Bamboo Garden Chinese",
    ],
    "Continental": [
        "Oak and Olive Bistro",
        "The Copper Skillet",
        "Lakeside Continental",
        "Hearthstone Kitchen",
        "The Grand Platter",
        "Maple and Thyme",
        "Seaside Continental Table",
    ],
    "Desserts": [
        "Sugar Cloud Patisserie",
        "Velvet Spoon Desserts",
        "Honeycomb Dessert Bar",
        "Frost and Crumb",
        "The Sweet Atelier",
        "Cocoa and Cream Studio",
        "Vanilla Bean Dessert House",
    ],
    "Healthy": [
        "Green Spoon Kitchen",
        "Fresh Roots Cafe",
        "Pure Harvest Table",
        "Sprout and Grain",
        "Nourish Bowl Co",
        "The Balanced Plate",
        "Vitality Kitchen",
    ],
    "Indian": [
        "Masala Junction",
        "Saffron Spice House",
        "Royal Rasoi",
        "Tadka Tales",
        "Desi Zaika Kitchen",
        "Curry Courtyard",
        "The Indian Tiffin",
    ],
    "Italian": [
        "Bella Tavola",
        "Olive and Basil Trattoria",
        "La Piazza Kitchen",
        "Casa di Pasta",
        "Tuscan Table",
        "Roma Oven and Grill",
        "Napoli Slice House",
    ],
    "Japanese": [
        "Tokyo Bento House",
        "Sakura Sushi Bar",
        "Kyoto Kitchen",
        "Osaka Ramen Works",
        "Nori and Rice",
        "Miso Moon Japanese",
        "Fuji Street Kitchen",
    ],
    "Mexican": [
        "Casa Verde Cantina",
        "El Camino Tacos",
        "La Salsa Kitchen",
        "Fiesta Mexicana",
        "Barrio Burrito Co",
        "Cactus and Corn",
        "Pico de Gallo Grill",
    ],
    "Middle Eastern": [
        "Cedar and Sumac",
        "Levant Grill House",
        "Desert Rose Kitchen",
        "Olive Grove Mezze",
        "Anatolia Table",
        "Beirut Street Eats",
        "The Copper Tagine",
    ],
    "Nepalese": [
        "Himalayan Hearth",
        "Kathmandu Kitchen",
        "Everest Momo House",
        "Sherpa Spice Table",
        "Gurkha Grill",
        "Pokhara Plate",
        "Mountain Yak Cafe",
    ],
    "North Indian": [
        "Punjabi Rasoi",
        "Amritsar Tandoor House",
        "Delhi Darbar",
        "The Royal Thali",
        "Pind Punjab Kitchen",
        "Kesar North Indian",
        "Tandoori Darbar",
    ],
    "Seafood": [
        "Coastal Catch Kitchen",
        "Ocean Pearl Seafood",
        "The Fishermans Table",
        "Bluewater Grill",
        "Salt and Sea Bistro",
        "Coral Reef Kitchen",
        "Seafarer Seafood House",
    ],
    "South Indian": [
        "Madras Tiffin House",
        "Udupi Express",
        "Malabar Spice Kitchen",
        "Coconut Grove Dosa",
        "Chennai Tiffin Co",
        "Idli and Dosa House",
        "Deccan Dosa Corner",
    ],
    "Thai": [
        "Bangkok Basil",
        "Lemongrass Thai Kitchen",
        "Siam Orchid Table",
        "Blue Elephant Thai",
        "Tuk Tuk Thai Street Food",
        "Thai Lotus Garden",
        "Khao San Kitchen",
    ],
}

BASE_DISHES_BY_CUISINE = {
    "American": [
        ("Smash Cheeseburger", 229, False, "Burgers"),
        ("BBQ Chicken Wings", 199, False, "Starters"),
        ("Mac and Cheese", 179, True, "Pasta"),
        ("Classic Hot Dog", 149, False, "Snacks"),
    ],
    "Bengali": [
        ("Shorshe Rui", 279, False, "Bengali Fish"),
        ("Aloo Potol Dalna", 179, True, "Bengali Mains"),
        ("Luchi with Cholar Dal", 149, True, "Breads"),
        ("Nolen Gur Payesh", 119, True, "Indian Sweets"),
    ],
    "Cafe": [
        ("Cappuccino", 129, True, "Coffee"),
        ("Grilled Cheese Sandwich", 179, True, "Sandwiches"),
        ("Blueberry Muffin", 99, True, "Desserts"),
        ("Avocado Toast", 189, True, "Breakfast"),
    ],
    "Chinese": [
        ("Mapo Tofu", 219, True, "Curries"),
        ("Dan Dan Noodles", 229, True, "Noodles"),
        ("Chicken Fried Rice", 199, False, "Rice"),
        ("Vegetable Spring Rolls", 139, True, "Starters"),
    ],
    "Continental": [
        ("Chicken Schnitzel", 299, False, "Chef Specials"),
        ("Caesar Salad", 199, True, "Salads"),
        ("Fish and Chips", 329, False, "Seafood"),
        ("French Onion Soup", 169, True, "Soups"),
    ],
    "Desserts": [
        ("Chocolate Lava Cake", 149, True, "Desserts"),
        ("Gulab Jamun", 89, True, "Indian Sweets"),
        ("Berry Cheesecake", 169, True, "Desserts"),
        ("Chocolate Brownie", 129, True, "Desserts"),
    ],
    "Healthy": [
        ("Avocado Grain Bowl", 289, True, "Bowls"),
        ("Quinoa Garden Salad", 249, True, "Salads"),
        ("Green Detox Smoothie", 159, True, "Beverages"),
        ("Grilled Tofu Plate", 269, True, "Chef Specials"),
    ],
    "Indian": [
        ("Butter Chicken", 279, False, "Curries"),
        ("Paneer Tikka", 229, True, "Starters"),
        ("Vegetable Biryani", 199, True, "Biryani"),
        ("Garlic Naan", 59, True, "Breads"),
    ],
    "Italian": [
        ("Margherita Pizza", 249, True, "Pizza"),
        ("Penne Arrabbiata", 229, True, "Pasta"),
        ("Chicken Parmigiana", 329, False, "Pasta"),
        ("Tiramisu", 179, True, "Desserts"),
    ],
    "Japanese": [
        ("Salmon Nigiri", 299, False, "Sushi"),
        ("Chicken Teriyaki", 279, False, "Chef Specials"),
        ("Miso Soup", 149, True, "Soups"),
        ("Tempura Prawns", 329, False, "Starters"),
    ],
    "Mexican": [
        ("Chicken Tacos", 219, False, "Tacos"),
        ("Bean Burrito", 199, True, "Burritos"),
        ("Guacamole", 149, True, "Starters"),
        ("Churros", 129, True, "Desserts"),
    ],
    "Middle Eastern": [
        ("Chicken Shawarma", 229, False, "Wraps"),
        ("Falafel Plate", 199, True, "Wraps"),
        ("Lamb Kofta", 289, False, "Kebabs"),
        ("Hummus Pita", 179, True, "Sides"),
    ],
    "Nepalese": [
        ("Chicken Momos", 169, False, "Momos"),
        ("Jhol Momos", 189, False, "Momos"),
        ("Chicken Sekuwa", 249, False, "Kebabs"),
        ("Thukpa Noodles", 199, False, "Noodles"),
    ],
    "North Indian": [
        ("Chole Bhature", 179, True, "Breads"),
        ("Shahi Paneer", 239, True, "Curries"),
        ("Tandoori Chicken", 329, False, "Tandoori"),
        ("Aloo Paratha", 129, True, "Breads"),
    ],
    "Seafood": [
        ("Grilled Salmon", 399, False, "Seafood"),
        ("Prawn Masala", 329, False, "Seafood"),
        ("Fish Curry", 299, False, "Seafood"),
        ("Calamari Fry", 279, False, "Starters"),
    ],
    "South Indian": [
        ("Masala Dosa", 159, True, "Dosa"),
        ("Idli Sambar", 99, True, "Breakfast"),
        ("Medu Vada", 99, True, "Snacks"),
        ("Lemon Rice", 149, True, "Rice"),
    ],
    "Thai": [
        ("Pad Thai", 249, True, "Noodles"),
        ("Thai Green Curry", 279, True, "Curries"),
        ("Tom Yum Soup", 199, False, "Soups"),
        ("Mango Sticky Rice", 189, True, "Desserts"),
    ],
}

if set(ADDITIONAL_RESTAURANTS_BY_CUISINE) != set(BASE_DISHES_BY_CUISINE):
    raise ValueError("Every added cuisine must have a matching starter menu.")

for cuisine, restaurant_names in ADDITIONAL_RESTAURANTS_BY_CUISINE.items():
    if len(restaurant_names) != 7:
        raise ValueError(f"{cuisine} must have exactly seven new restaurants.")
    for restaurant_name in restaurant_names:
        if restaurant_name in DATA:
            raise ValueError(f"Restaurant already exists: {restaurant_name}")
        DATA[restaurant_name] = (cuisine, BASE_DISHES_BY_CUISINE[cuisine])

SPECIALTY_DISHES = {
    "Indian": [
        "Butter Chicken", "Paneer Tikka", "Dal Tadka", "Chicken Tikka Masala",
        "Chole Bhature", "Kadai Paneer", "Mutton Rogan Josh", "Aloo Paratha",
        "Jeera Rice", "Palak Paneer",
    ],
    "Bengali": [
        "Kosha Mangsho", "Shorshe Ilish", "Chingri Malai Curry", "Bengali Fish Fry",
        "Aloo Posto", "Cholar Dal", "Mishti Doi", "Luchi", "Beguni", "Basanti Pulao",
    ],
    "South Indian": [
        "Rava Dosa", "Onion Uttapam", "Podi Idli", "Medu Vada", "Appam with Stew",
        "Lemon Rice", "Curd Rice", "Chicken 65", "Sambar Rice", "Pongal",
    ],
    "North Indian": [
        "Paneer Tikka", "Dal Makhani", "Tandoori Roti", "Chicken Tikka",
        "Chole Bhature", "Palak Paneer", "Malai Kofta", "Amritsari Kulcha",
        "Rogan Josh", "Shahi Paneer",
    ],
    "Italian": [
        "Lasagna", "Spaghetti Carbonara", "Mushroom Risotto", "Ravioli", "Gnocchi",
        "Bruschetta", "Caprese Salad", "Four Cheese Pizza", "Pesto Gnocchi", "Tiramisu",
    ],
    "Chinese": [
        "Kung Pao Chicken", "Mapo Tofu", "Veg Manchurian", "Dan Dan Noodles",
        "Chow Mein", "Hot and Sour Soup", "Dim Sum", "Sweet and Sour Chicken",
        "Sesame Chicken", "Szechuan Fried Rice",
    ],
    "Japanese": [
        "Salmon Nigiri", "Tuna Roll", "Tempura Prawns", "Chicken Teriyaki",
        "Miso Soup", "Tonkotsu Ramen", "Udon Noodles", "Yakitori", "Edamame", "Gyoza",
    ],
    "American": [
        "BBQ Ribs", "Buffalo Wings", "Mac and Cheese", "Pulled Pork Sandwich",
        "Grilled Cheese", "Chicken Tenders", "Loaded Nachos", "Caesar Salad",
        "Classic Hot Dog", "Milkshake",
    ],
    "Mexican": [
        "Cheese Quesadilla", "Chicken Enchiladas", "Nachos Supreme", "Carne Asada",
        "Chicken Fajitas", "Tostada", "Elote", "Guacamole", "Churros", "Mexican Rice",
    ],
    "Thai": [
        "Massaman Curry", "Tom Yum Soup", "Pad Kra Pao", "Pad See Ew", "Panang Curry",
        "Mango Sticky Rice", "Thai Basil Chicken", "Som Tum Salad", "Chicken Satay",
        "Coconut Rice",
    ],
    "Middle Eastern": [
        "Lamb Kofta", "Chicken Shawarma", "Falafel Plate", "Hummus with Pita",
        "Baba Ganoush", "Fattoush Salad", "Tabouleh", "Manakish", "Lamb Mandi", "Baklava",
    ],
    "Desserts": [
        "Cheesecake", "Tiramisu", "Chocolate Lava Cake", "Apple Pie", "Red Velvet Cake",
        "Panna Cotta", "Baklava", "Mango Kulfi", "Rasmalai", "Ice Cream Sundae",
        "Blueberry Muffin", "Carrot Cake", "Churros", "Fruit Tart", "Lemon Tart",
        "Creme Brulee", "Banana Split", "Chocolate Mousse", "Waffles", "Pancakes",
        "Chocolate Brownie", "Gulab Jamun", "Tres Leches Cake", "Sticky Toffee Pudding",
        "Coconut Macaroons", "Peach Cobbler", "Apple Crumble", "Mango Cheesecake",
        "Vanilla Pudding", "Strawberry Shortcake",
    ],
    "Healthy": [
        "Quinoa Power Bowl", "Avocado Toast", "Chickpea Salad", "Lentil Soup",
        "Grilled Tofu Bowl", "Protein Power Bowl", "Kale Salad", "Sweet Potato Bowl",
        "Overnight Oats", "Green Smoothie",
    ],
    "Seafood": [
        "Grilled Prawns", "Fish Curry", "Lobster Roll", "Prawn Tempura", "Crab Cakes",
        "Fish Tacos", "Seafood Pasta", "Clam Chowder", "Garlic Butter Shrimp", "Fish Soup",
    ],
    "Nepalese": [
        "Buff Momo", "Jhol Momo", "Thukpa", "Dal Bhat", "Sel Roti", "Chow Mein",
        "Aloo Tama", "Sekuwa", "Chatamari", "Gundruk Soup",
    ],
    "Cafe": [
        "Latte", "Espresso", "Mocha", "Chicken Panini", "Avocado Sandwich",
        "Croissant", "Blueberry Muffin", "Club Sandwich", "Pesto Toast", "Iced Coffee",
    ],
    "Continental": [
        "Scrambled Eggs", "French Toast", "Mushroom Omelette", "Hash Browns",
        "Grilled Chicken", "Fish and Chips", "Chicken Salad", "Baked Potato",
        "Belgian Waffles", "Eggs Benedict",
    ],
}

COMMON_DISHES = [
    "French Fries", "Potato Wedges", "Garden Salad", "Tomato Soup", "Steamed Rice",
    "Garlic Bread", "Masala Lemonade", "Iced Tea", "Soft Drink", "Bottled Water",
    "Chocolate Brownie", "Vanilla Ice Cream", "Fruit Bowl", "Crispy Corn",
    "Onion Rings", "House Special Combo", "Grilled Vegetables", "Masala Chai",
    "Fresh Lime Soda", "Cheese Toast",
    "Paneer Pakora", "Onion Bhaji", "Hara Bhara Kebab", "Corn Cheese Balls",
    "Veg Seekh Kebab", "Stuffed Mushrooms", "Crispy Potato Bites",
    "Spicy Peanut Chaat", "Aloo Tikki", "Mixed Vegetable Pakora",
    "Chicken Wings", "Chicken Lollipop", "Fish Fingers", "Prawn Koliwada",
    "Chicken Nuggets", "Tandoori Fish Tikka", "Pepper Chicken", "Lamb Chops",
    "Chicken Popcorn", "Chilli Garlic Prawns",
    "Greek Salad", "Caesar Salad", "Coleslaw", "Cucumber Salad",
    "Roasted Beet Salad", "Corn Salad", "Potato Salad", "Fruit and Nut Salad",
    "Sweet Corn Soup", "Manchow Soup", "Vegetable Clear Soup",
    "Chicken Clear Soup", "Mushroom Soup", "Tomato Basil Soup", "Veggie Soup",
    "Lentil Soup",
    "Mango Lassi", "Salted Lassi", "Masala Buttermilk", "Orange Juice",
    "Mango Juice", "Lemon Iced Tea", "Coconut Water", "Strawberry Milkshake",
    "Fresh Orange Soda", "Ginger Ale", "Mango Smoothie", "Cold Coffee",
    "Jalebi", "Kheer", "Kulfi", "Rasgulla", "Caramel Custard", "Donut",
    "Chocolate Truffle", "Choco Chip Cookie", "Bread Pudding", "Coconut Barfi",
    "Peanut Chikki", "Mango Sorbet",
    "Tandoori Roti", "Butter Roti", "Plain Paratha", "Laccha Paratha",
    "Stuffed Kulcha", "Jeera Pulao", "Vegetable Fried Rice", "Egg Fried Rice",
    "Garlic Naan", "Cheese Naan",
    "Tomato Basil Pasta", "Penne Alfredo", "Chicken Alfredo Pasta",
    "BBQ Chicken Pizza", "Farmhouse Pizza", "Grilled Veg Sandwich",
    "Paneer Wrap", "Egg Roll", "Chicken Tikka Wrap", "Veggie Burger",
    "Crispy Fish Burger", "Baked Macaroni", "Grilled Chicken Salad",
    "Classic Pancakes", "Masala Papad", "Raita", "Cucumber Raita",
    "Plain Yogurt", "Pickled Vegetables", "Garlic Dip", "Mint Chutney",
    "Tamarind Chutney",
]

TARGET_DISH_COUNT = 100
CATEGORY_MIN_DISH_COUNT = 15
CATEGORY_MIN_RESTAURANT_COUNT = 5
CATEGORY_RESTAURANT_TARGETS = {"Indian Sweets": 15}

POPULAR_DISHES = {
    "Chicken Biryani",
    "Margherita Pizza",
    "Veg Hakka Noodles",
    "Kosha Mangsho",
    "Masala Dosa",
    "Tandoori Chicken",
    "California Roll",
    "Pesto Penne",
    "Classic Cheeseburger",
    "Chicken Burrito",
    "Pad Thai",
    "Seekh Kebab",
    "Mysore Masala Dosa",
    "Chocolate Brownie",
    "Avocado Grain Bowl",
    "Prawn Curry",
    "Chicken Momos",
    "Cappuccino",
    "Chicken Shawarma",
    "Pancake Stack",
}

CATEGORY_DISHES = {
    "Bengali Fish": ("Bengal Bites", [
        "Bhetki Paturi", "Doi Maach", "Pabda Jhol", "Rui Kalia", "Ilish Bhapa",
        "Koi Macher Jhol", "Parshe Jhol", "Bhetki Shorshe", "Chitol Muitha",
        "Fish Kabiraji", "Loitta Fry", "Pomfret Bhapa", "Prawn Cutlet",
        "Bhetki Fish Curry",
    ]),
    "Bengali Mains": ("Bengal Bites", [
        "Shukto", "Mochar Ghonto", "Echor Chingri", "Potoler Dorma", "Dhoka Dalna",
        "Chhanar Dalna", "Aloo Phulkopir Dalna", "Niramish Chorchori",
        "Begun Basanti", "Kochu Shaak", "Chingri Bhapa", "Bengali Veg Thali",
        "Bengali Mutton Thali", "Macher Matha Diye Dal",
    ]),
    "Biryani": ("Spice Route", [
        "Hyderabadi Dum Biryani", "Lucknowi Chicken Biryani",
        "Kolkata Mutton Biryani", "Egg Biryani", "Paneer Biryani",
        "Mushroom Biryani", "Malabar Biryani", "Sindhi Biryani",
        "Ambur Biryani", "Thalassery Biryani", "Keema Biryani",
        "Fish Biryani", "Kathal Biryani", "Chicken Dum Biryani",
    ]),
    "Bowls": ("Green Bowl", [
        "Mediterranean Buddha Bowl", "Teriyaki Tofu Bowl",
        "Roasted Vegetable Grain Bowl", "Spicy Chickpea Bowl",
        "Brown Rice Power Bowl", "Falafel Quinoa Bowl",
        "Sweet Potato Tahini Bowl", "Crispy Tofu Rice Bowl",
        "Thai Peanut Noodle Bowl", "Poke Style Veggie Bowl",
        "Grilled Chicken Quinoa Bowl", "Rainbow Veggie Bowl",
        "Avocado Edamame Bowl", "Lentil and Kale Bowl",
    ]),
    "Breakfast": ("The Breakfast Club", [
        "Avocado Egg Toast", "Masala Omelette Toast", "Banana Oat Pancakes",
        "Blueberry French Toast", "Egg and Cheese Muffin",
        "Spinach Feta Omelette", "Breakfast Burrito", "Granola Yogurt Parfait",
        "Masala Poha", "Vegetable Upma", "Ragi Idli Breakfast Plate",
        "Chia Seed Pudding", "Breakfast Hash with Eggs",
        "Smoked Salmon Bagel",
    ]),
    "Burgers": ("Burger Barn", [
        "BBQ Beef Burger", "Double Smash Burger", "Mushroom Swiss Burger",
        "Bacon Cheeseburger", "Spicy Jalapeno Burger", "Crispy Paneer Burger",
        "Peri Peri Chicken Burger", "Classic Veggie Deluxe Burger",
        "Truffle Cheese Burger", "Blue Cheese Beef Burger", "Grilled Turkey Burger",
        "Chipotle Chicken Burger", "Fish Fillet Burger", "Southern Fried Chicken Burger",
    ]),
    "Burritos": ("Taco Fiesta", [
        "Beef and Bean Burrito", "Carnitas Burrito", "Barbacoa Burrito",
        "Veggie Rice Burrito", "Chili Paneer Burrito", "Spicy Tofu Burrito",
        "Breakfast Burrito Bowl", "Shrimp Burrito", "Steak Fajita Burrito",
        "Black Bean Burrito", "Chipotle Chicken Burrito", "Mushroom Burrito",
        "Pulled Pork Burrito", "Roasted Veggie Burrito",
    ]),
    "Coffee": ("Cafe Mosaic", [
        "Americano", "Flat White", "Cortado", "Macchiato", "Affogato",
        "Irish Coffee", "Turkish Coffee", "Vietnamese Iced Coffee",
        "Caramel Macchiato", "Vanilla Latte", "Hazelnut Mocha",
        "Doppio Espresso", "Decaf Cappuccino", "Iced Americano",
    ]),
    "Dosa": ("Dosa District", [
        "Set Dosa", "Neer Dosa", "Pesarattu", "Ghee Roast Dosa",
        "Ragi Dosa", "Paper Roast Dosa", "Onion Rava Dosa", "Cheese Dosa",
        "Paneer Dosa", "Cheese Masala Dosa", "Tomato Uttapam",
        "Podi Masala Dosa", "Ghee Podi Dosa", "Kara Dosa",
    ]),
    "Indian Sweets": ("Sweet Cravings", [
        "Nolen Gur Sandesh", "Kesar Peda", "Kaju Katli", "Soan Papdi",
        "Agra Petha", "Motichoor Ladoo", "Besan Ladoo", "Balushahi",
        "Anarsa", "Mysore Pak", "Chenna Poda", "Patishapta",
        "Ras Kadam", "Mohanthal", "Kalakand", "Ghewar", "Malai Chop",
        "Badam Halwa", "Carrot Halwa", "Moong Dal Halwa", "Pista Roll",
        "Kesar Roll", "Dry Fruit Ladoo", "Til Ladoo", "Rava Kesari",
        "Shahi Tukda", "Malpua with Rabri", "Gajar Ka Halwa",
        "Double Ka Meetha", "Phirni", "Imarti", "Coconut Ladoo",
        "Kesar Pista Kulfi", "Thandai Kulfi", "Kaju Pista Katli",
        "Chandrakala", "Khoya Jalebi", "Mango Rabri", "Chirote", "Modak",
        "Puran Poli", "Shrikhand", "Aamras Puri", "Basundi",
        "Pistachio Baklava",
    ]),
    "Kebabs": ("Kebab Junction", [
        "Galouti Kebab", "Shami Kebab", "Boti Kebab", "Kakori Kebab",
        "Reshmi Kebab", "Tangdi Kebab", "Chicken Malai Kebab", "Dahi Kebab",
        "Paneer Malai Tikka Kebab", "Mutton Galouti Kebab",
        "Afghani Chicken Kebab", "Hariyali Chicken Kebab",
        "Achari Paneer Tikka Kebab", "Tandoori Mushroom Kebab",
    ]),
    "Momos": ("Momo House", [
        "Veg Fried Momos", "Chicken Fried Momos", "Paneer Momos",
        "Tandoori Veg Momos", "Tandoori Chicken Momos", "Corn Cheese Momos",
        "Chilli Chicken Momos", "Schezwan Paneer Momos", "Kothey Momos",
        "Jhol Chicken Momos", "Spinach Corn Momos", "Mutton Momos",
        "Cheese Burst Momos", "Momo Platter",
    ]),
    "Noodles": ("Wok & Roll", [
        "Chilli Garlic Hakka Noodles", "Singapore Rice Noodles",
        "Chicken Chow Mein", "Vegetable Chow Mein", "Schezwan Hakka Noodles",
        "Burnt Garlic Noodles", "Pad See Ew Noodles", "Udon Stir Fry",
        "Cantonese Egg Noodles", "Soba Vegetable Noodles",
        "Dan Dan Chicken Noodles", "Spicy Peanut Noodles",
        "Garlic Sesame Noodles", "Shanghai Stir Fried Noodles",
    ]),
    "Pasta": ("Pasta Piazza", [
        "Lemon Ricotta Pasta", "Mushroom Alfredo Penne", "Chicken Pesto Pasta",
        "Arrabbiata Fusilli", "Seafood Linguine", "Baked Spinach Cannelloni",
        "Sausage Rigatoni", "Lemon Butter Spaghetti", "Pappardelle Bolognese",
        "Roasted Pepper Orzo", "Truffle Tagliatelle", "Lobster Ravioli",
        "Tomato Mascarpone Gnocchi", "Chicken Parmesan Pasta",
    ]),
    "Pizza": ("Pizza Corner", [
        "Four Seasons Pizza", "Neapolitan Margherita Pizza",
        "Pesto Chicken Pizza", "Spinach Ricotta Pizza", "Buffalo Mozzarella Pizza",
        "Truffle Mushroom Pizza", "Roasted Veggie Pizza", "Spicy Salami Pizza",
        "Tandoori Paneer Pizza", "White Sauce Chicken Pizza",
        "Caramelized Onion Pizza", "Garlic Prawn Pizza",
        "Mediterranean Feta Pizza", "Smoky BBQ Paneer Pizza",
    ]),
    "Sandwiches": ("Cafe Mosaic", [
        "Roast Chicken Club Sandwich", "Caprese Panini", "Tuna Melt Sandwich",
        "Grilled Cheese and Tomato Sandwich", "Turkey Avocado Sandwich",
        "Cucumber Cream Cheese Sandwich", "Smoked Salmon Bagel Sandwich",
        "Pulled Pork Sandwich", "Egg Salad Sandwich", "Roast Beef Ciabatta",
        "Pesto Mozzarella Sandwich", "Chicken Caesar Wrap Sandwich",
        "Falafel Pita Sandwich", "Chipotle Veggie Sandwich",
    ]),
    "Seafood": ("Seafood Shack", [
        "Crab Masala", "Tandoori Prawns", "Seer Fish Fry", "Pomfret Tawa Fry",
        "Basa Fillet", "Lobster Thermidor", "Squid Pepper Fry", "Crab Curry",
        "Prawn Moilee", "Fish Moilee", "Seafood Platter",
        "Grilled Tuna Steak", "Fish Tikka", "Butter Garlic Calamari",
    ]),
    "Snacks": ("Dosa District", [
        "Vegetable Samosa", "Pani Puri", "Dahi Puri", "Bhel Puri", "Sev Puri",
        "Kachori", "Vada Pav", "Pav Bhaji", "Dhokla", "Khandvi",
        "Samosa Chaat", "Aloo Chaat", "Bread Pakora", "Matar Kulcha",
    ]),
    "Starters": ("Wok & Roll", [
        "Chilli Baby Corn", "Crispy Chilli Potato", "Drums of Heaven",
        "Paneer 65", "Gobi Manchurian Dry", "Chicken Manchurian Dry",
        "Honey Chilli Potato", "Salt and Pepper Paneer", "Crispy Lotus Stem",
        "Mushroom Pepper Fry", "Dragon Chicken", "Chilli Garlic Fish",
        "Golden Fried Prawns", "Veg Crystal Dumplings",
    ]),
    "Sushi": ("Sushi Harbor", [
        "Spicy Tuna Roll", "Ebi Tempura Roll", "Dragon Roll", "Philadelphia Roll",
        "Rainbow Roll", "Unagi Nigiri", "Yellowtail Nigiri",
        "Salmon Avocado Roll", "Cucumber Maki", "Shrimp Nigiri", "Spider Roll",
        "Salmon Sashimi", "Tuna Sashimi", "Spicy Salmon Hand Roll",
    ]),
    "Tacos": ("Taco Fiesta", [
        "Beef Barbacoa Tacos", "Al Pastor Tacos", "Fish Baja Tacos",
        "Carnitas Tacos", "Shrimp Street Tacos", "Mushroom Tacos",
        "Birria Tacos", "Chicken Tinga Tacos", "Black Bean Tacos",
        "Pork Belly Tacos", "Crispy Cauliflower Tacos", "Steak Street Tacos",
        "Chipotle Shrimp Tacos", "Pulled Jackfruit Tacos",
    ]),
    "Tandoori": ("Tandoori Trails", [
        "Tandoori Paneer Tikka", "Tandoori Prawns", "Tandoori Aloo",
        "Tandoori Mushroom", "Tandoori Soya Chaap", "Tandoori Broccoli",
        "Tandoori Cauliflower", "Tandoori Lamb Chops", "Tandoori Seekh Kebab",
        "Tandoori Malai Chicken", "Tandoori Achari Chicken",
        "Tandoori Pineapple", "Tandoori Soya Tikka", "Tandoori Fish Masala",
    ]),
}

CATEGORY_RESTAURANTS = {
    "Bengali Fish": ["Bengal Bites", "Seafood Shack", "Sushi Harbor", "Wok & Roll", "Thai Orchid"],
    "Bengali Mains": ["Bengal Bites", "Spice Route", "Curry Leaf", "Tandoori Trails", "Dosa District"],
    "Biryani": ["Spice Route", "Bengal Bites", "Curry Leaf", "Tandoori Trails", "Dosa District"],
    "Bowls": ["Green Bowl", "Thai Orchid", "Sushi Harbor", "Cafe Mosaic", "Taco Fiesta"],
    "Breakfast": ["The Breakfast Club", "Cafe Mosaic", "Sweet Cravings", "Green Bowl", "Curry Leaf"],
    "Burgers": ["Burger Barn", "Cafe Mosaic", "Taco Fiesta", "Pizza Corner", "Momo House"],
    "Burritos": ["Taco Fiesta", "Burger Barn", "Cafe Mosaic", "Pizza Corner", "Green Bowl"],
    "Coffee": ["Cafe Mosaic", "The Breakfast Club", "Sweet Cravings", "Green Bowl", "Burger Barn"],
    "Dosa": ["Dosa District", "Curry Leaf", "Spice Route", "Bengal Bites", "Tandoori Trails"],
    "Indian Sweets": [
        "Sweet Cravings",
        "Bengal Bites",
        "Spice Route",
        "Curry Leaf",
        "Dosa District",
        "Tandoori Trails",
        "Kebab Junction",
        "Cafe Mosaic",
        "The Breakfast Club",
        "Green Bowl",
        "Pizza Corner",
        "Pasta Piazza",
        "Burger Barn",
        "Taco Fiesta",
        "Thai Orchid",
    ],
    "Kebabs": ["Kebab Junction", "Tandoori Trails", "Spice Route", "Bengal Bites", "Curry Leaf"],
    "Momos": ["Momo House", "Wok & Roll", "Cafe Mosaic", "Taco Fiesta", "Thai Orchid"],
    "Noodles": ["Wok & Roll", "Thai Orchid", "Momo House", "Sushi Harbor", "Kebab Junction"],
    "Pasta": ["Pasta Piazza", "Pizza Corner", "Cafe Mosaic", "Green Bowl", "Burger Barn"],
    "Pizza": ["Pizza Corner", "Pasta Piazza", "Burger Barn", "Cafe Mosaic", "Taco Fiesta"],
    "Sandwiches": ["Cafe Mosaic", "The Breakfast Club", "Burger Barn", "Green Bowl", "Sweet Cravings"],
    "Seafood": ["Seafood Shack", "Sushi Harbor", "Thai Orchid", "Wok & Roll", "Bengal Bites"],
    "Snacks": ["Dosa District", "Curry Leaf", "Spice Route", "Bengal Bites", "Cafe Mosaic"],
    "Starters": ["Wok & Roll", "Thai Orchid", "Tandoori Trails", "Kebab Junction", "Taco Fiesta"],
    "Sushi": ["Sushi Harbor", "Seafood Shack", "Wok & Roll", "Thai Orchid", "Green Bowl"],
    "Tacos": ["Taco Fiesta", "Burger Barn", "Seafood Shack", "Wok & Roll", "Green Bowl"],
    "Tandoori": ["Tandoori Trails", "Spice Route", "Bengal Bites", "Kebab Junction", "Curry Leaf"],
}


def dish_category(name):
    name = name.lower()
    if any(word in name for word in (
        "cake", "brownie", "pie", "tart", "pudding", "ice cream", "churro",
        "tiramisu", "jalebi", "kheer", "kulfi", "rasgulla", "custard", "donut",
        "cookie", "barfi", "chikki", "sorbet",
    )):
        return "Desserts"
    if any(word in name for word in (
        "coffee", "latte", "espresso", "mocha", "tea", "lemonade", "drink",
        "smoothie", "water", "juice", "lassi", "buttermilk", "milkshake", "soda",
        "ginger ale",
    )):
        return "Beverages"
    if "salad" in name:
        return "Salads"
    if "soup" in name:
        return "Soups"
    if any(word in name for word in ("dosa", "idli", "uttapam", "vada", "pongal")):
        return "Dosa"
    if any(word in name for word in ("rice", "risotto", "biryani", "pilaf")):
        return "Rice"
    if any(word in name for word in ("noodle", "ramen", "udon", "pasta", "gnocchi", "lasagna", "ravioli", "spaghetti")):
        return "Noodles" if any(word in name for word in ("noodle", "ramen", "udon")) else "Pasta"
    if any(word in name for word in ("bread", "naan", "roti", "paratha", "toast", "croissant", "pita", "manakish")):
        return "Breads"
    if any(word in name for word in ("burger", "sandwich", "panini", "hot dog")):
        return "Burgers" if "burger" in name else "Sandwiches"
    if any(word in name for word in ("taco", "burrito", "fajita", "quesadilla", "enchilada", "tostada", "nacho")):
        return "Tacos"
    if any(word in name for word in ("wrap", "shawarma", "kebab", "kofta", "falafel", "momo", "dumpling", "sekuwa")):
        return "Wraps"
    if any(word in name for word in ("fries", "wedges", "rings", "crispy corn", "garlic bread")):
        return "Sides"
    if any(word in name for word in ("curry", "masala", "tikka", "dal", "stew", "korma")):
        return "Curries"
    return "Chef Specials"


def is_vegetarian(name):
    non_vegetarian_terms = (
        "chicken", "mutton", "lamb", "fish", "prawn", "shrimp", "beef", "pork",
        "salmon", "tuna", "crab", "lobster", "seafood", "bacon", "sausage", "egg",
        "eggs",
        "omelette", "buff", "meat",
    )
    return not re.search(
        r"\b(" + "|".join(non_vegetarian_terms) + r")\b",
        name.lower(),
    )


def complete_menu(restaurant_name, cuisine, existing_dishes):
    dishes = list(existing_dishes)
    names = {dish[0].lower() for dish in dishes}
    candidates = [*SPECIALTY_DISHES[cuisine], *COMMON_DISHES]

    for name in candidates:
        if name.lower() in names:
            continue
        is_veg = is_vegetarian(name)
        digest = hashlib.sha256(f"{restaurant_name}:{name}".encode()).digest()
        price = (99 if is_veg else 149) + int.from_bytes(digest[:2], "big") % 260
        dishes.append((name, price, is_veg, dish_category(name)))
        names.add(name.lower())
        if len(dishes) == TARGET_DISH_COUNT:
            break

    if len(dishes) != TARGET_DISH_COUNT:
        raise ValueError(
            f"{restaurant_name} must have exactly {TARGET_DISH_COUNT} unique menu items."
        )
    return dishes


def create_category_dish(restaurant, category, name):
    is_veg = is_vegetarian(name)
    digest = hashlib.sha256(f"{restaurant.name}:{name}".encode()).digest()
    price = (99 if is_veg else 149) + int.from_bytes(digest[:2], "big") % 260
    return Dish.objects.create(
        restaurant=restaurant,
        name=name,
        price=price,
        is_veg=is_veg,
        is_popular=False,
        category=category,
        image_url=dish_photo_path(
            name,
            category.name,
            is_veg,
            identity=f"{restaurant.name}:{name}",
        ),
        description=f"Freshly made {name.lower()}.",
    )


class Command(BaseCommand):
    help = "Insert or refresh the demo restaurants and menu"

    def handle(self, *args, **options):
        for restaurant_name, (cuisine, base_dishes) in DATA.items():
            dishes = complete_menu(restaurant_name, cuisine, base_dishes)
            restaurant_slug = slugify(restaurant_name)
            first_dish = dishes[0]
            restaurant, _ = Restaurant.objects.update_or_create(
                slug=restaurant_slug,
                defaults={
                    "name": restaurant_name,
                    "cuisine": cuisine,
                    "image_url": dish_photo_path(
                        first_dish[0],
                        first_dish[3],
                        first_dish[2],
                        identity=restaurant_slug,
                    ),
                    "description": f"Freshly prepared {cuisine} favourites.",
                    "address": "Park Street, Kolkata",
                    "rating": 4.3,
                },
            )
            for name, price, is_veg, category_name in dishes:
                category_slug = slugify(category_name)
                category, _ = Category.objects.get_or_create(
                    slug=category_slug,
                    defaults={"name": category_name},
                )
                Dish.objects.update_or_create(
                    restaurant=restaurant,
                    name=name,
                    defaults={
                        "price": price,
                        "is_veg": is_veg,
                        "is_popular": name in POPULAR_DISHES,
                        "category": category,
                        "image_url": dish_photo_path(
                            name,
                            category_name,
                            is_veg,
                            identity=f"{restaurant.name}:{name}",
                        ),
                        "description": f"Freshly made {name.lower()}.",
                    },
                )

        for category_name, (restaurant_name, dish_names) in CATEGORY_DISHES.items():
            category, _ = Category.objects.get_or_create(
                slug=slugify(category_name),
                defaults={"name": category_name},
            )
            restaurant = Restaurant.objects.get(slug=slugify(restaurant_name))
            category_count = Dish.objects.filter(category=category).count()

            for name in dish_names:
                if category_count >= CATEGORY_MIN_DISH_COUNT:
                    break
                if Dish.objects.filter(restaurant=restaurant, name__iexact=name).exists():
                    continue
                create_category_dish(restaurant, category, name)
                category_count += 1

            if category_count < CATEGORY_MIN_DISH_COUNT:
                raise ValueError(
                    f"{category_name} has fewer than {CATEGORY_MIN_DISH_COUNT} dishes."
                )

            restaurant_count = (
                Dish.objects.filter(category=category)
                .values("restaurant_id")
                .distinct()
                .count()
            )
            target_restaurant_count = CATEGORY_RESTAURANT_TARGETS.get(
                category_name,
                CATEGORY_MIN_RESTAURANT_COUNT,
            )
            available_names = list(dish_names)
            for candidate_restaurant_name in CATEGORY_RESTAURANTS[category_name]:
                if restaurant_count >= target_restaurant_count:
                    break
                candidate_restaurant = Restaurant.objects.get(
                    slug=slugify(candidate_restaurant_name)
                )
                if Dish.objects.filter(
                    restaurant=candidate_restaurant, category=category
                ).exists():
                    continue
                for name in available_names:
                    if Dish.objects.filter(
                        restaurant=candidate_restaurant, name__iexact=name
                    ).exists():
                        continue
                    create_category_dish(candidate_restaurant, category, name)
                    available_names.remove(name)
                    restaurant_count += 1
                    break

            if restaurant_count < target_restaurant_count:
                raise ValueError(
                    f"{category_name} is available at fewer than "
                    f"{target_restaurant_count} restaurants."
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Demo catalog ready: {Restaurant.objects.count()} restaurants, "
                f"{Dish.objects.count()} dishes."
            )
        )
