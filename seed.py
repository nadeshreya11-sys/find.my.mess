import os
import shutil
from datetime import datetime, timedelta
from app import create_app
from models import db, User, Mess, Review, Booking

def seed_database():
    app = create_app()
    with app.app_context():
        # Drop existing tables and recreate them to ensure a clean database
        db.drop_all()
        db.create_all()

        print("Database schema initialized. Seeding sample records...")

        # 1. Create Users
        # Admin account
        admin = User(
            name="Main Administrator",
            email="admin@findmymess.com",
            phone="9999988888",
            gender="male",
            role="admin",
            is_active=True
        )
        admin.set_password("adminpassword")
        db.session.add(admin)

        # Mess Owner 1
        owner1 = User(
            name="Ramesh Sharma",
            email="owner1@findmymess.com",
            phone="9876543210",
            gender="male",
            role="owner",
            is_active=True
        )
        owner1.set_password("ownerpassword")
        db.session.add(owner1)

        # Mess Owner 2
        owner2 = User(
            name="Priya Patel",
            email="owner2@findmymess.com",
            phone="9876543211",
            gender="female",
            role="owner",
            is_active=True
        )
        owner2.set_password("ownerpassword")
        db.session.add(owner2)

        # Student / Regular User 1 (Amit Kumar - Male)
        student1 = User(
            name="Amit Kumar",
            email="student1@findmymess.com",
            phone="9000011111",
            gender="male",
            role="user",
            is_active=True
        )
        student1.set_password("studentpassword")
        db.session.add(student1)

        # Student / Regular User 2 (Sneha Rao - Female)
        student2 = User(
            name="Sneha Rao",
            email="student2@findmymess.com",
            phone="9000022222",
            gender="female",
            role="user",
            is_active=True
        )
        student2.set_password("studentpassword")
        db.session.add(student2)

        # Save users to database first so we get their IDs
        db.session.commit()

        # 2. Setup images for sample messes
        src_image = os.path.join(app.config['BASE_DIR'], 'static', 'images', 'hero.jpg')
        uploads_dir = app.config['UPLOAD_FOLDER']
        
        image_filenames = [
            "balaji_veg.jpg",
            "annpurna.jpg",
            "priyas_nonveg.jpg",
            "south_indian.jpg",
            "punjabi_zaika.jpg"
        ]
        
        if os.path.exists(src_image):
            for name in image_filenames:
                dest = os.path.join(uploads_dir, name)
                shutil.copy(src_image, dest)
            print("Successfully copied sample images to uploads folder.")

        # 3. Create Sample Messes with separated pricing and delivery configuration
        # Mess 1 (Owner 1 - Ramesh)
        mess1 = Mess(
            name="Shree Balaji Pure Veg Mess",
            description="Home-style pure vegetarian Gujarati and Rajasthani meals. Clean, hygienic seating, and warm hospitality. Unlimited Roti, Dal, Rice and Salad served every day.",
            address="Street 2, Vidhyanagar, opposite College Gate 1",
            location="Near Campus Gate 1",
            price_boys=2200.0,
            price_girls=2000.0,
            price_per_plate=80.0,
            has_delivery=True,
            delivery_charge=15.0,
            contact="9876543210",
            menu="Mon: Roti, Dal, Rice, Aloo Jeera\nTue: Roti, Kadhi, Khichdi, Bhindi Masala\nWed: Roti, Dal Fry, Rice, Paneer Butter Masala\nThu: Roti, Veg Pulao, Mix Veg Dry\nFri: Puri, Chole, Rice, Suji Halwa\nSat: Roti, Dal Tadka, Jeera Rice, Baingan Bharta\nSun: Closed",
            image="balaji_veg.jpg",
            status="approved",
            owner_id=owner1.id
        )
        db.session.add(mess1)

        # Mess 2 (Owner 1 - Ramesh)
        mess2 = Mess(
            name="Annpurna Tiffin Service",
            description="Super affordable, hot, and hygienic tiffin services delivered directly to your PG, flat, or hostel room. We focus on low-oil, low-spice meals suitable for daily eating.",
            address="Plot 120, Sector 3-B, near Central Park circle",
            location="Sector 3",
            price_boys=1800.0,
            price_girls=1700.0,
            price_per_plate=70.0,
            has_delivery=True,
            delivery_charge=10.0,
            contact="9876543210",
            menu="Daily Tiffin Pack contains:\n- 4 Butter-less Rotis\n- Steamed Basmati Rice\n- Seasonal Vegetable Subji\n- Homestyle Yellow Dal\n- Pickle, Salad and Buttermilk\n\nNote: Special Sweet (Gulab Jamun/Kheer) included on Sunday afternoons.",
            image="annpurna.jpg",
            status="approved",
            owner_id=owner1.id
        )
        db.session.add(mess2)

        # Mess 3 (Owner 2 - Priya)
        mess3 = Mess(
            name="Priya's Homely Non-Veg Mess",
            description="Delicious home-cooked Indian meals. Featuring authentic chicken curry, egg masala, and fish curry on Wednesdays, Fridays, and Sundays. Full hygiene guaranteed.",
            address="Block C, Sector 3, close to Girls Hostel lane",
            location="Sector 3",
            price_boys=2800.0,
            price_girls=2600.0,
            price_per_plate=120.0,
            has_delivery=False,
            delivery_charge=0.0,
            contact="9876543211",
            menu="Veg Days (Mon, Tue, Thu, Sat):\n- Roti, Dal, Mix Veg dry, Rice, Curd\n\nNon-Veg Days (Wed, Fri, Sun):\n- Special Chicken Gravy or Egg Masala with Basmati Rice, Onion salad, and Parotta",
            image="priyas_nonveg.jpg",
            status="approved",
            owner_id=owner2.id
        )
        db.session.add(mess3)

        # Mess 4 (Owner 2 - Priya)
        mess4 = Mess(
            name="South Indian Food Corner",
            description="Craving idli, crispy dosas, or authentic sambar? Look no further. We serve traditional Tamil and Kannada style breakfast and meals daily. Run by chefs from Mysore.",
            address="Shop No. 12, Student Plaza, Vidhyanagar",
            location="Near Campus Gate 1",
            price_boys=2000.0,
            price_girls=1900.0,
            price_per_plate=75.0,
            has_delivery=True,
            delivery_charge=12.0,
            contact="9876543211",
            menu="Breakfast (7:30 AM - 10:30 AM):\n- Idli, Vada, Masala Dosa, Lemon Rice with Coconut chutney & Sambar\n\nLunch/Dinner (12:30 PM - 9:30 PM):\n- Steamed Rice, Mysore Sambar, Rasam, Cabbage Poriyal, Appalam, Curd",
            image="south_indian.jpg",
            status="approved",
            owner_id=owner2.id
        )
        db.session.add(mess4)

        # Mess 5 (Owner 1 - Ramesh) - PENDING APPROVAL
        mess5 = Mess(
            name="Punjabi Zaika Tiffin",
            description="Rich, spicy, and authentic North Indian Punjabi food. Famous for Dal Makhani, Kadhai Paneer, and hot Tandoori rotis. Recommended for engineering students looking for hearty meals.",
            address="Sector 1-A, Lane 5, near Tech Park",
            location="Near Campus Gate 2",
            price_boys=2500.0,
            price_girls=2400.0,
            price_per_plate=100.0,
            has_delivery=False,
            delivery_charge=0.0,
            contact="9876543210",
            menu="Mon: Dal Makhani, Jeera Rice, 3 Butter Roti\nTue: Matar Paneer, Plain Rice, Roti\nWed: Rajma, Steamed Rice, Roti, Salad\nThu: Kadhai Veg, Dal Tadka, Rice, Roti\nFri: Shahi Paneer, Veg Biryani, Roti\nSat: Chole Bhature, Rice, Butter Milk\nSun: Special Chicken Biryani / Paneer Pulav",
            image="punjabi_zaika.jpg",
            status="pending",
            owner_id=owner1.id
        )
        db.session.add(mess5)

        # Commit messes
        db.session.commit()

        # 4. Create Sample Bookings (Subscriptions & 1-day)
        now = datetime.utcnow()

        # Student 1 (Amit Kumar): Active subscription that expires in 1 day (Warning test)
        # Should display warning banner since days_left <= 2
        booking_amit = Booking(
            user_id=student1.id,
            mess_id=mess1.id,
            booking_type="monthly",
            amount_paid=2200.0, # Boys price
            has_delivery=False,
            start_date=now - timedelta(days=29),
            end_date=now + timedelta(days=1)
        )
        db.session.add(booking_amit)

        # Student 1 also has a past 1-day booking
        daily_amit = Booking(
            user_id=student1.id,
            mess_id=mess2.id,
            booking_type="daily",
            amount_paid=70.0 + 10.0, # Plate price + delivery
            has_delivery=True,
            start_date=now - timedelta(days=15),
            end_date=now - timedelta(days=14)
        )
        db.session.add(daily_amit)

        # Student 2 (Sneha Rao): Expirying booking that ended 3 days ago (Block test)
        # On login/request, this should trigger auto-suspension
        booking_sneha = Booking(
            user_id=student2.id,
            mess_id=mess3.id,
            booking_type="monthly",
            amount_paid=2600.0, # Girls price
            has_delivery=False,
            start_date=now - timedelta(days=33),
            end_date=now - timedelta(days=3)
        )
        db.session.add(booking_sneha)

        # 5. Create Sample Reviews
        rev1 = Review(
            rating=5,
            comment="Excellent vegetarian food! It tastes exactly like home-cooked food. Not too spicy or oily, which is perfect for students living in hostels.",
            user_id=student1.id,
            mess_id=mess1.id
        )
        rev2 = Review(
            rating=4,
            comment="Clean environment and very friendly owner. The Gujarati Khichdi on Tuesday is fantastic! Worth the monthly price.",
            user_id=student2.id,
            mess_id=mess1.id
        )
        rev3 = Review(
            rating=4,
            comment="Super fast delivery, tiffin is always hot. Price is very low, food is decent and light. Highly recommended for daily subscription.",
            user_id=student1.id,
            mess_id=mess2.id
        )
        rev4 = Review(
            rating=5,
            comment="The chicken curry on Wednesday is out of this world! They serve huge portions. A bit expensive, but completely worth the money.",
            user_id=student2.id,
            mess_id=mess3.id
        )

        db.session.add(rev1)
        db.session.add(rev2)
        db.session.add(rev3)
        db.session.add(rev4)

        db.session.commit()

        print("Database successfully seeded with new pricing and booking structures:")
        print(" - Amit Kumar: Monthly subscription expires in 1 day (triggers warning).")
        print(" - Sneha Rao: Monthly subscription expired 3 days ago (triggers suspension).")

if __name__ == '__main__':
    seed_database()
