import hashlib

from django.utils.text import slugify


IMAGE_BY_CATEGORY = {
    "biryani": ("er4d081765186828.jpg", "xrttsx1487339558.jpg"),
    "curries": ("wyxwsp1486979827.jpg", "wuxrtu1483564410.jpg"),
    "breads": ("se5vhk1764114880.jpg",),
    "pizza": ("x0lk931587671540.jpg",),
    "sides": ("grhn401765687086.jpg", "urtpqw1487341253.jpg"),
    "pasta": ("0jv5gx1661040802.jpg", "llcbn01574260722.jpg"),
    "noodles": ("ip5xtp1769779958.jpg", "wuyd2h1765655837.jpg"),
    "rice": ("wuyd2h1765655837.jpg", "er4d081765186828.jpg"),
    "starters": ("nz0lg71784671684.jpg", "oemdp11779556068.jpg"),
    "bengali-mains": ("9ya6o71780262651.jpg",),
    "bengali-fish": ("r7mcjm1780261264.jpg",),
    "dosa": ("wuxrtu1483564410.jpg", "urtpqw1487341253.jpg"),
    "breakfast": ("rwuyqx1511383174.jpg", "utxryw1511721587.jpg"),
    "tandoori": ("wyxwsp1486979827.jpg", "tyywsw1505930373.jpg"),
    "sushi": ("g046bb1663960946.jpg",),
    "burgers": ("44bzep1761848278.jpg", "vdwloy1713225718.jpg"),
    "tacos": ("uvuyxu1503067369.jpg", "dk70uv1784670127.jpg"),
    "burritos": ("qtuwxu1468233098.jpg", "tvtxpq1511464705.jpg"),
    "kebabs": ("04axct1763793018.jpg", "lgmnff1763789847.jpg"),
    "snacks": ("grhn401765687086.jpg", "tyywsw1505930373.jpg"),
    "desserts": ("yypvst1511386427.jpg", "sywswr1511383814.jpg"),
    "indian-sweets": ("gl92ih1789802951.jpg", "yypvst1511386427.jpg"),
    "bowls": ("k29viq1585565980.jpg", "tvtxpq1511464705.jpg"),
    "salads": ("k29viq1585565980.jpg",),
    "seafood": ("r7mcjm1780261264.jpg", "1548772327.jpg"),
    "momos": ("oemdp11779556068.jpg", "grhn401765687086.jpg"),
    "coffee": ("coffee-unsplash.jpg",),
    "sandwiches": ("sbx7n71587673021.jpg", "vdwloy1713225718.jpg"),
    "wraps": ("kcv6hj1598733479.jpg", "i8l2fu1763742525.jpg"),
    "beverages": ("coffee-unsplash.jpg",),
    "soups": ("stpuws1511191310.jpg", "x0mreq1784577446.jpg"),
    "chef-specials": (
        "wyxwsp1486979827.jpg",
        "x0lk931587671540.jpg",
        "er4d081765186828.jpg",
        "yypvst1511386427.jpg",
    ),
}
FALLBACK_IMAGE = "x0lk931587671540.jpg"
MEAL_IMAGE_BASE = "https://www.themealdb.com/images/media/meals"
UNSPLASH_COFFEE_IMAGE = (
    "https://images.unsplash.com/photo-1495474472287-4d71bcdd2085"
    "?auto=format&fit=crop&w=640&q=80"
)
RESTAURANT_IMAGE_CATEGORIES = {
    "american": "burgers",
    "bengali": "bengali-mains",
    "cafe": "coffee",
    "chinese": "noodles",
    "continental": "chef-specials",
    "desserts": "desserts",
    "healthy": "salads",
    "indian": "biryani",
    "italian": "pasta",
    "japanese": "sushi",
    "mexican": "tacos",
    "middle-eastern": "kebabs",
    "nepalese": "momos",
    "north-indian": "curries",
    "seafood": "seafood",
    "south-indian": "dosa",
    "thai": "noodles",
}


def dish_photo_path(name, category, is_veg=False, identity=None):
    image = dish_photo_filename(name, category, is_veg, identity)
    return f"/images/dishes/{image}"


def dish_photo_url(name, category, is_veg=False, identity=None):
    image = dish_photo_filename(name, category, is_veg, identity)
    return _photo_url(image)


def restaurant_photo_path(name, cuisine, identity=None):
    category = RESTAURANT_IMAGE_CATEGORIES.get(slugify(cuisine), "chef-specials")
    image = dish_photo_filename(name, category, identity=identity)
    return f"/images/dishes/{image}"


def restaurant_photo_url(name, cuisine, identity=None):
    category = RESTAURANT_IMAGE_CATEGORIES.get(slugify(cuisine), "chef-specials")
    image = dish_photo_filename(name, category, identity=identity)
    return _photo_url(image)


def _photo_url(image):
    if image == "coffee-unsplash.jpg":
        return UNSPLASH_COFFEE_IMAGE
    return f"{MEAL_IMAGE_BASE}/{image}"


def dish_photo_filename(name, category, is_veg=False, identity=None):
    category_slug = slugify(category)
    if category_slug == "curries":
        images = (
            ("wuxrtu1483564410.jpg",)
            if is_veg
            else ("wyxwsp1486979827.jpg", "9ya6o71780262651.jpg")
        )
    else:
        images = IMAGE_BY_CATEGORY.get(category_slug, (FALLBACK_IMAGE,))

    seed = identity or name
    index = int.from_bytes(hashlib.sha256(seed.encode("utf-8")).digest()[:4], "big")
    return images[index % len(images)]
