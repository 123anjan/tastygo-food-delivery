from pathlib import Path
from django.test import SimpleTestCase, TestCase

from .dish_photos import (
    FALLBACK_IMAGE,
    IMAGE_BY_CATEGORY,
    UNSPLASH_COFFEE_IMAGE,
    dish_photo_path,
    dish_photo_url,
    restaurant_photo_path,
    restaurant_photo_url,
)
from .models import Category, Dish, Restaurant
from .serializers import DishSearchSerializer, DishSerializer, RestaurantListSerializer
from .management.commands.seed_menu import (
    ADDITIONAL_RESTAURANTS_BY_CUISINE,
    BASE_DISHES_BY_CUISINE,
    COMMON_DISHES,
    CATEGORY_DISHES,
    CATEGORY_RESTAURANTS,
    CATEGORY_MIN_RESTAURANT_COUNT,
    CATEGORY_RESTAURANT_TARGETS,
    DATA,
    NEW_BENGALI_RESTAURANTS,
    SPECIALTY_DISHES,
    complete_menu,
)


class SeedMenuTests(SimpleTestCase):
    def test_every_seeded_restaurant_has_100_unique_dishes(self):
        for restaurant_name, (cuisine, base_dishes) in DATA.items():
            with self.subTest(restaurant=restaurant_name):
                dishes = complete_menu(restaurant_name, cuisine, base_dishes)
                self.assertEqual(len(dishes), 100)
                self.assertEqual(len({dish[0].casefold() for dish in dishes}), 100)

    def test_menu_generation_is_deterministic(self):
        restaurant_name, (cuisine, base_dishes) = next(iter(DATA.items()))

        self.assertEqual(
            complete_menu(restaurant_name, cuisine, base_dishes),
            complete_menu(restaurant_name, cuisine, base_dishes),
        )

    def test_category_expansions_have_enough_unique_dishes(self):
        for category_name, (_, dish_names) in CATEGORY_DISHES.items():
            with self.subTest(category=category_name):
                self.assertGreaterEqual(len(dish_names), 14)
                self.assertEqual(len({name.casefold() for name in dish_names}), len(dish_names))

    def test_expanded_categories_are_assigned_to_five_restaurants(self):
        self.assertEqual(set(CATEGORY_DISHES), set(CATEGORY_RESTAURANTS))
        for category_name, restaurant_names in CATEGORY_RESTAURANTS.items():
            with self.subTest(category=category_name):
                target = CATEGORY_RESTAURANT_TARGETS.get(
                    category_name,
                    CATEGORY_MIN_RESTAURANT_COUNT,
                )
                self.assertEqual(len(set(restaurant_names)), target)
                self.assertEqual(
                    restaurant_names[0],
                    CATEGORY_DISHES[category_name][0],
                )

    def test_adds_fifty_unique_bengali_dishes_to_five_new_restaurants(self):
        new_dishes = [
            dish
            for restaurant_name in NEW_BENGALI_RESTAURANTS
            for dish in DATA[restaurant_name][1]
        ]
        existing_names = {
            dish[0].casefold()
            for restaurant_name, (_, dishes) in DATA.items()
            if restaurant_name not in NEW_BENGALI_RESTAURANTS
            and restaurant_name
            not in ADDITIONAL_RESTAURANTS_BY_CUISINE["Bengali"]
            for dish in dishes
        }
        existing_names.update(
            dish.casefold()
            for dishes in SPECIALTY_DISHES.values()
            for dish in dishes
        )
        existing_names.update(dish.casefold() for dish in COMMON_DISHES)
        existing_names.update(
            dish.casefold()
            for _, dish_names in CATEGORY_DISHES.values()
            for dish in dish_names
        )
        added_names = {dish[0].casefold() for dish in new_dishes}

        self.assertEqual(len(NEW_BENGALI_RESTAURANTS), 5)
        self.assertEqual(len(new_dishes), 50)
        self.assertEqual(len(added_names), 50)
        self.assertTrue(
            all(DATA[name][0] == "Bengali" for name in NEW_BENGALI_RESTAURANTS)
        )
        self.assertFalse(added_names & existing_names)

    def test_adds_seven_restaurants_for_each_cuisine(self):
        self.assertEqual(
            set(ADDITIONAL_RESTAURANTS_BY_CUISINE),
            set(BASE_DISHES_BY_CUISINE),
        )
        self.assertEqual(
            set(ADDITIONAL_RESTAURANTS_BY_CUISINE),
            set(SPECIALTY_DISHES),
        )
        all_names = [
            name
            for restaurant_names in ADDITIONAL_RESTAURANTS_BY_CUISINE.values()
            for name in restaurant_names
        ]
        self.assertEqual(len(all_names), 119)
        self.assertEqual(len(set(all_names)), 119)
        for cuisine, restaurant_names in ADDITIONAL_RESTAURANTS_BY_CUISINE.items():
            with self.subTest(cuisine=cuisine):
                self.assertEqual(len(restaurant_names), 7)
                self.assertTrue(
                    all(DATA[name][0] == cuisine for name in restaurant_names)
                )


class DishPhotoTests(SimpleTestCase):
    def test_all_category_photos_are_bundled_jpegs(self):
        photo_names = {FALLBACK_IMAGE}
        for filenames in IMAGE_BY_CATEGORY.values():
            photo_names.update(filenames)
        photo_names.add("9ya6o71780262651.jpg")
        photo_directory = (
            Path(__file__).resolve().parents[3]
            / "frontend"
            / "public"
            / "images"
            / "dishes"
        )

        for photo_name in photo_names:
            with self.subTest(photo=photo_name):
                photo = photo_directory / photo_name
                self.assertTrue(photo.is_file())
                self.assertEqual(photo.read_bytes()[:3], b"\xff\xd8\xff")

    def test_photo_paths_use_local_category_photos(self):
        self.assertEqual(
            dish_photo_path("Latte", "Coffee"),
            "/images/dishes/coffee-unsplash.jpg",
        )
        self.assertEqual(
            dish_photo_url("Latte", "Coffee"),
            UNSPLASH_COFFEE_IMAGE,
        )
        self.assertTrue(
            restaurant_photo_url("Spice Route", "Indian").startswith(
                "https://www.themealdb.com/images/media/meals/"
            )
        )
        self.assertTrue(
            restaurant_photo_path("Spice Route", "Indian").startswith(
                "/images/dishes/"
            )
        )


class CatalogPhotoSerializerTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Desserts", slug="desserts")
        self.restaurant = Restaurant.objects.create(
            name="Sweet House",
            slug="sweet-house",
            cuisine="Indian",
        )
        self.dish = Dish.objects.create(
            restaurant=self.restaurant,
            category=self.category,
            name="Gulab Jamun",
            price="12.50",
        )

    def test_api_uses_online_photos_with_local_fallbacks(self):
        request = self.client.get("/").wsgi_request
        dish_data = DishSerializer(
            self.dish,
            context={"request": request},
        ).data
        restaurant_data = RestaurantListSerializer(
            self.restaurant,
            context={"request": request},
        ).data

        self.assertTrue(
            dish_data["image_url"].startswith(
                "https://www.themealdb.com/images/media/meals/"
            )
        )
        self.assertTrue(dish_data["local_image_url"].startswith("/images/dishes/"))
        self.assertTrue(
            restaurant_data["image_url"].startswith(
                "https://www.themealdb.com/images/media/meals/"
            )
        )
        self.assertTrue(restaurant_data["local_image_url"].startswith("/images/dishes/"))

    def test_dish_search_includes_restaurant_details_and_common_discount(self):
        request = self.client.get("/").wsgi_request
        data = DishSearchSerializer(
            self.dish,
            context={"request": request},
        ).data

        self.assertEqual(data["restaurant_details"]["name"], self.restaurant.name)
        self.assertEqual(data["discount_percent"], 50)
