# server/seed.py

from random import randint, choice
from faker import Faker
from app import app
from models import db, Restaurant, Pizza, RestaurantPizza

fake = Faker()

def seed_database():
    with app.app_context():
        # Delete existing data
        print("Deleting data...")
        RestaurantPizza.query.delete()
        Restaurant.query.delete()
        Pizza.query.delete()
        
        # Create restaurants
        print("Creating restaurants...")
        restaurants = []
        restaurant_names = [
            "Karen's Pizza Shack",
            "Sanjay's Pizza",
            "Kiki's Pizza",
            "Tony's Pizza Palace",
            "Mario's Pizzeria",
            "Luigi's Pizza House",
            "Bella's Italian Pizza",
            "Pizza Paradise",
            "The Pizza Place",
            "Crusty's Pizza"
        ]
        
        for name in restaurant_names:
            restaurant = Restaurant(
                name=name,
                address=fake.address()
            )
            restaurants.append(restaurant)
        
        db.session.add_all(restaurants)
        
        # Create pizzas
        print("Creating pizzas...")
        pizzas = []
        pizza_data = [
            ("Emma", "Dough, Tomato Sauce, Cheese"),
            ("Geri", "Dough, Tomato Sauce, Cheese, Pepperoni"),
            ("Melanie", "Dough, Sauce, Ricotta, Red peppers, Mustard"),
            ("Margherita", "Dough, Tomato Sauce, Fresh Mozzarella, Basil"),
            ("Hawaiian", "Dough, Tomato Sauce, Cheese, Ham, Pineapple"),
            ("Meat Lovers", "Dough, Tomato Sauce, Cheese, Pepperoni, Sausage, Bacon"),
            ("Veggie", "Dough, Tomato Sauce, Cheese, Bell Peppers, Onions, Mushrooms"),
            ("BBQ Chicken", "Dough, BBQ Sauce, Cheese, Grilled Chicken, Red Onions"),
            ("Buffalo Chicken", "Dough, Buffalo Sauce, Cheese, Chicken, Ranch Drizzle"),
            ("Supreme", "Dough, Tomato Sauce, Cheese, Pepperoni, Sausage, Peppers, Onions"),
            ("White Pizza", "Dough, Olive Oil, Ricotta, Mozzarella, Garlic"),
            ("Pesto", "Dough, Pesto Sauce, Mozzarella, Sun-dried Tomatoes"),
            ("Four Cheese", "Dough, Tomato Sauce, Mozzarella, Cheddar, Parmesan, Ricotta"),
            ("Mushroom", "Dough, Tomato Sauce, Cheese, Assorted Mushrooms, Truffle Oil"),
            ("Spinach Artichoke", "Dough, White Sauce, Spinach, Artichoke Hearts, Cheese")
        ]
        
        for name, ingredients in pizza_data:
            pizza = Pizza(
                name=name,
                ingredients=ingredients
            )
            pizzas.append(pizza)
        
        db.session.add_all(pizzas)
        
        # Create restaurant_pizzas (join table)
        print("Creating restaurant pizzas...")
        restaurant_pizzas = []
        
        # Ensure each restaurant has at least 1-5 pizzas
        for restaurant in restaurants:
            num_pizzas = randint(1, 5)
            selected_pizzas = set()
            
            for _ in range(num_pizzas):
                pizza = choice(pizzas)
                # Avoid duplicate pizza-restaurant combinations
                while pizza in selected_pizzas:
                    pizza = choice(pizzas)
                selected_pizzas.add(pizza)
                
                restaurant_pizza = RestaurantPizza(
                    restaurant=restaurant,
                    pizza=pizza,
                    price=randint(1, 30)
                )
                restaurant_pizzas.append(restaurant_pizza)
        
        db.session.add_all(restaurant_pizzas)
        
        # Commit all changes
        db.session.commit()
        
        print(f"✅ Seeded {len(restaurants)} restaurants")
        print(f"✅ Seeded {len(pizzas)} pizzas")
        print(f"✅ Seeded {len(restaurant_pizzas)} restaurant-pizza relationships")
        print("Database seeding complete!")

if __name__ == "__main__":
    seed_database()