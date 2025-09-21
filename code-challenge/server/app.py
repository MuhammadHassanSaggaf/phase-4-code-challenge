# server/app.py

from flask import Flask, request, make_response, jsonify
from flask_migrate import Migrate
from flask_restful import Api, Resource
from flask_cors import CORS
from models import db, Restaurant, Pizza, RestaurantPizza

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.json.compact = False

migrate = Migrate(app, db)

db.init_app(app)

# Initialize Flask-RESTful
api = Api(app)

# Enable CORS
CORS(app)


class Restaurants(Resource):
    def get(self):
        """GET /restaurants - Return all restaurants"""
        restaurants = Restaurant.query.all()
        return [restaurant.to_dict(only=('id', 'name', 'address')) 
                for restaurant in restaurants], 200


class RestaurantByID(Resource):
    def get(self, id):
        """GET /restaurants/<int:id> - Return a specific restaurant"""
        restaurant = Restaurant.query.filter_by(id=id).first()
        
        if not restaurant:
            return {"error": "Restaurant not found"}, 404
        
        # Include restaurant_pizzas with nested pizza data
        return restaurant.to_dict(only=(
            'id', 'name', 'address', 
            'restaurant_pizzas.id', 
            'restaurant_pizzas.price',
            'restaurant_pizzas.pizza_id',
            'restaurant_pizzas.restaurant_id',
            'restaurant_pizzas.pizza.id',
            'restaurant_pizzas.pizza.name',
            'restaurant_pizzas.pizza.ingredients'
        )), 200
    
    def delete(self, id):
        """DELETE /restaurants/<int:id> - Delete a restaurant"""
        restaurant = Restaurant.query.filter_by(id=id).first()
        
        if not restaurant:
            return {"error": "Restaurant not found"}, 404
        
        db.session.delete(restaurant)
        db.session.commit()
        
        return '', 204


class Pizzas(Resource):
    def get(self):
        """GET /pizzas - Return all pizzas"""
        pizzas = Pizza.query.all()
        return [pizza.to_dict(only=('id', 'name', 'ingredients')) 
                for pizza in pizzas], 200


class RestaurantPizzas(Resource):
    def post(self):
        """POST /restaurant_pizzas - Create a new RestaurantPizza"""
        data = request.get_json()
        
        try:
            # Create new RestaurantPizza
            restaurant_pizza = RestaurantPizza(
                price=data.get('price'),
                pizza_id=data.get('pizza_id'),
                restaurant_id=data.get('restaurant_id')
            )
            
            db.session.add(restaurant_pizza)
            db.session.commit()
            
            # Return the created restaurant_pizza with nested data
            return restaurant_pizza.to_dict(only=(
                'id', 'price', 'pizza_id', 'restaurant_id',
                'pizza.id', 'pizza.name', 'pizza.ingredients',
                'restaurant.id', 'restaurant.name', 'restaurant.address'
            )), 201
            
        except ValueError as e:
            # Handle validation errors
            db.session.rollback()
            return {"errors": ["validation errors"]}, 400
        except Exception as e:
            # Handle other errors
            db.session.rollback()
            return {"errors": ["validation errors"]}, 400


# Add resources to API
api.add_resource(Restaurants, '/restaurants')
api.add_resource(RestaurantByID, '/restaurants/<int:id>')
api.add_resource(Pizzas, '/pizzas')
api.add_resource(RestaurantPizzas, '/restaurant_pizzas')


# Alternative implementation using Flask routes (if you prefer not to use Flask-RESTful)
# You can uncomment this section and comment out the Flask-RESTful implementation above

"""
@app.route('/restaurants', methods=['GET'])
def get_restaurants():
    restaurants = Restaurant.query.all()
    return jsonify([restaurant.to_dict(only=('id', 'name', 'address')) 
                    for restaurant in restaurants]), 200

@app.route('/restaurants/<int:id>', methods=['GET'])
def get_restaurant(id):
    restaurant = Restaurant.query.filter_by(id=id).first()
    
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404
    
    return jsonify(restaurant.to_dict(only=(
        'id', 'name', 'address', 
        'restaurant_pizzas.id', 
        'restaurant_pizzas.price',
        'restaurant_pizzas.pizza_id',
        'restaurant_pizzas.restaurant_id',
        'restaurant_pizzas.pizza.id',
        'restaurant_pizzas.pizza.name',
        'restaurant_pizzas.pizza.ingredients'
    ))), 200

@app.route('/restaurants/<int:id>', methods=['DELETE'])
def delete_restaurant(id):
    restaurant = Restaurant.query.filter_by(id=id).first()
    
    if not restaurant:
        return jsonify({"error": "Restaurant not found"}), 404
    
    db.session.delete(restaurant)
    db.session.commit()
    
    return '', 204

@app.route('/pizzas', methods=['GET'])
def get_pizzas():
    pizzas = Pizza.query.all()
    return jsonify([pizza.to_dict(only=('id', 'name', 'ingredients')) 
                    for pizza in pizzas]), 200

@app.route('/restaurant_pizzas', methods=['POST'])
def create_restaurant_pizza():
    data = request.get_json()
    
    try:
        restaurant_pizza = RestaurantPizza(
            price=data.get('price'),
            pizza_id=data.get('pizza_id'),
            restaurant_id=data.get('restaurant_id')
        )
        
        db.session.add(restaurant_pizza)
        db.session.commit()
        
        return jsonify(restaurant_pizza.to_dict(only=(
            'id', 'price', 'pizza_id', 'restaurant_id',
            'pizza.id', 'pizza.name', 'pizza.ingredients',
            'restaurant.id', 'restaurant.name', 'restaurant.address'
        ))), 201
        
    except ValueError as e:
        db.session.rollback()
        return jsonify({"errors": ["validation errors"]}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"errors": ["validation errors"]}), 400
"""

if __name__ == "__main__":
    app.run(port=5555, debug=True)