from sqlalchemy.orm import Session
from .models.cars import CarTable

def seed_cars(db: Session):
    if db.query(CarTable).first():
        print("Cars already exist. Skipping seed.")
        return

    cars_data = [
        {"name": "Nissan Skyline GT-R (R34)", "desc": "The ultimate JDM icon.", "url": "https://images.unsplash.com/photo-1580273916550-e323be2ae537?auto=format&fit=crop&q=80&w=800"},
        {"name": "Toyota Supra MK4", "desc": "The 2JZ masterpiece.", "url": "https://images.unsplash.com/photo-1627008119017-f89d9704a799?q=80&w=764&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D"},
        {"name": "Porsche 911 Turbo S", "desc": "The daily supercar.", "url": "https://images.unsplash.com/photo-1503376780353-7e6692767b70?auto=format&fit=crop&q=80&w=800"},
        {"name": "Mazda RX-7 FD", "desc": "Rotary engine perfection.", "url": "https://images.unsplash.com/photo-1727383114270-28aae0ae56e7?q=80&w=870&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D"},
        {"name": "BMW M3 (E30)", "desc": "The sports sedan king.", "url": "https://images.unsplash.com/photo-1555215695-3004980ad54e?auto=format&fit=crop&q=80&w=800"},
        {"name": "Ferrari F40", "desc": "Turbocharged masterpiece.", "url": "https://images.unsplash.com/photo-1592198084033-aade902d1aae?auto=format&fit=crop&q=80&w=800"},
        {"name": "Ford Mustang 1967", "desc": "Pure American muscle.", "url": "https://images.unsplash.com/photo-1584345604476-8ec5e12e42dd?auto=format&fit=crop&q=80&w=800"},
        {"name": "Honda NSX", "desc": "The everyday supercar.", "url": "https://images.unsplash.com/photo-1619925840813-da56acb9e26e?w=500&auto=format&fit=crop&q=60&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8M3x8aG9uZGElMjBuc3h8ZW58MHx8MHx8fDA%3D"},
        {"name": "Lamborghini Countach", "desc": "The poster car legend.", "url": "https://images.unsplash.com/photo-1729244226086-366ad9015d5a?q=80&w=870&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D"},
        {"name": "Subaru Impreza 22B", "desc": "Rally legend for the streets.", "url": "https://images.unsplash.com/photo-1611170502062-89d96e409986?q=80&w=894&auto=format&fit=crop&ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8fA%3D%3D"}
    ]

    for car in cars_data:
        new_car = CarTable(
            name=car["name"],
            description=car["desc"],
            image_url=car["url"]
        )
        db.add(new_car)
    
    db.commit()
    print("Successfully seeded 10 cars!")
