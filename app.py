import os
from datetime import datetime, timedelta
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename

# Import config, database models, forms, and custom role decorators
from config import Config
from models import db, User, Mess, Review, Booking
from forms import RegistrationForm, LoginForm, ProfileForm, MessForm, ReviewForm
from decorators import admin_required, owner_required

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize database
    db.init_app(app)

    # Ensure upload directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize Flask-Login manager
    login_manager = LoginManager()
    login_manager.login_view = 'login'
    login_manager.login_message_category = 'warning'
    login_manager.init_app(app)

    # User loader for session management
    @login_manager.user_loader
    def load_user(user_id):
        user = User.query.get(int(user_id))
        if user and user.is_active:
            return user
        return None

    # Helper function to validate image extensions
    def allowed_file(filename):
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

    # --- Subscription Expiry & Account Suspension Hook ---
    @app.before_request
    def check_expired_subscriptions():
        # Only run check for authenticated regular users
        if current_user.is_authenticated and current_user.role == 'user':
            # Get their latest monthly subscription
            active_sub = Booking.query.filter_by(
                user_id=current_user.id, 
                booking_type='monthly'
            ).order_by(Booking.end_date.desc()).first()
            
            # If the user has a subscription and it has expired, deactivate/block them
            if active_sub and datetime.utcnow() > active_sub.end_date:
                current_user.is_active = False
                db.session.commit()
                logout_user()
                flash('Your account has been suspended due to an expired or unpaid monthly subscription. Please contact the administrator or your mess owner to renew.', 'danger')

    # --- Error Handlers (Beginner Friendly Tailwind templates) ---
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('errors/500.html'), 500

    # --- Public Routes ---

    # 1. Homepage
    @app.route('/')
    def home():
        # Display up to 3 approved messes
        featured_messes = Mess.query.filter_by(status='approved').order_by(Mess.created_at.desc()).limit(3).all()
        return render_template('index.html', featured_messes=featured_messes)

    # 2. Mess Listing Page
    @app.route('/messes')
    def messes_list():
        # Get query and filter parameters from the GET request
        search_query = request.args.get('search', '').strip()
        location_filter = request.args.get('location', '').strip()
        max_price = request.args.get('max_price', '').strip()
        min_rating = request.args.get('min_rating', '').strip()

        # Start query fetching only approved messes
        query = Mess.query.filter_by(status='approved')

        # Apply search filter (mess name or location)
        if search_query:
            query = query.filter(
                (Mess.name.like(f"%{search_query}%")) | 
                (Mess.location.like(f"%{search_query}%"))
            )

        # Apply location filter
        if location_filter:
            query = query.filter_by(location=location_filter)

        # Apply max price filter (checks price based on whichever is lower or boys monthly price by default)
        if max_price:
            try:
                query = query.filter(Mess.price_boys <= float(max_price))
            except ValueError:
                pass

        # Fetch messes from query
        messes = query.all()

        # Apply rating filter in Python
        if min_rating:
            try:
                min_r = float(min_rating)
                messes = [m for m in messes if m.average_rating >= min_r]
            except ValueError:
                pass

        # Extract distinct locations for the filter dropdown
        all_locations = db.session.query(Mess.location).filter_by(status='approved').distinct().all()
        locations = [loc[0] for loc in all_locations if loc[0]]

        return render_template('messes.html', messes=messes, locations=locations)

    # 3. Mess Details Page
    @app.route('/messes/<int:mess_id>')
    def mess_detail(mess_id):
        # Fetch mess or raise 404 if not found
        mess = Mess.query.get_or_404(mess_id)
        
        # If the mess is not approved, only the owner or an admin can view it
        if mess.status != 'approved':
            if not current_user.is_authenticated or (current_user.role != 'admin' and current_user.id != mess.owner_id):
                abort(403)

        review_form = ReviewForm()
        return render_template('mess_detail.html', mess=mess, review_form=review_form)

    # 4. User Registration Route
    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif current_user.role == 'owner':
                return redirect(url_for('owner_dashboard'))
            return redirect(url_for('user_dashboard'))

        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(
                name=form.name.data.strip(),
                email=form.email.data.lower().strip(),
                phone=form.phone.data.strip(),
                gender=form.gender.data,
                role=form.role.data,
                is_active=True
            )
            user.set_password(form.password.data)
            
            db.session.add(user)
            db.session.commit()
            
            flash('Registration successful! You can now log in.', 'success')
            return redirect(url_for('login'))
        
        return render_template('register.html', form=form)

    # 5. User Login Route
    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            if current_user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif current_user.role == 'owner':
                return redirect(url_for('owner_dashboard'))
            return redirect(url_for('user_dashboard'))

        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data.lower().strip()).first()
            
            if user and user.check_password(form.password.data):
                if not user.is_active:
                    flash('Your account is suspended. Please contact the administrator.', 'danger')
                    return render_template('login.html', form=form)
                
                login_user(user)
                flash(f'Welcome back, {user.name}!', 'success')
                
                if user.role == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user.role == 'owner':
                    return redirect(url_for('owner_dashboard'))
                else:
                    return redirect(url_for('user_dashboard'))
            else:
                flash('Invalid email address or password. Please try again.', 'danger')
                
        return render_template('login.html', form=form)

    # 6. Logout Route
    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out successfully.', 'success')
        return redirect(url_for('home'))


    # --- User Protected Routes ---

    # 1. User Dashboard
    @app.route('/dashboard')
    @login_required
    def user_dashboard():
        if current_user.role == 'owner':
            return redirect(url_for('owner_dashboard'))
        elif current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
            
        # Get active monthly subscription (if any)
        active_sub = Booking.query.filter_by(
            user_id=current_user.id,
            booking_type='monthly'
        ).order_by(Booking.end_date.desc()).first()
        
        days_left = None
        show_warning = False
        
        if active_sub:
            if datetime.utcnow() <= active_sub.end_date:
                # Compute exact days/time remaining
                delta = active_sub.end_date - datetime.utcnow()
                seconds_left = delta.total_seconds()
                days_left = int(seconds_left // 86400)
                
                # Check if it's ending in 2 days or less
                if 0 <= seconds_left <= (2 * 86400):
                    show_warning = True

        # Calculate total monthly charges paid by the user
        monthly_bookings = Booking.query.filter_by(
            user_id=current_user.id,
            booking_type='monthly'
        ).all()
        total_monthly_paid = sum(b.amount_paid for b in monthly_bookings)

        # Get all booking history for this user
        all_bookings = Booking.query.filter_by(
            user_id=current_user.id
        ).order_by(Booking.created_at.desc()).all()

        return render_template(
            'user/dashboard.html', 
            active_sub=active_sub, 
            days_left=days_left, 
            show_warning=show_warning,
            total_monthly_paid=total_monthly_paid,
            all_bookings=all_bookings
        )

    # 2. User Profile Edit
    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        form = ProfileForm()
        if form.validate_on_submit():
            current_user.name = form.name.data.strip()
            current_user.phone = form.phone.data.strip()
            db.session.commit()
            flash('Profile updated successfully!', 'success')
            
            if current_user.role == 'owner':
                return redirect(url_for('owner_dashboard'))
            return redirect(url_for('user_dashboard'))
            
        elif request.method == 'GET':
            form.name.data = current_user.name
            form.phone.data = current_user.phone
            
        return render_template('user/profile.html', form=form)


    # --- Review System Routes ---

    # 1. Add Review
    @app.route('/messes/<int:mess_id>/review', methods=['POST'])
    @login_required
    def add_review(mess_id):
        if current_user.role != 'user':
            flash('Only student/regular accounts can write reviews.', 'danger')
            return redirect(url_for('mess_detail', mess_id=mess_id))

        form = ReviewForm()
        if form.validate_on_submit():
            review = Review(
                rating=int(form.rating.data),
                comment=form.comment.data.strip(),
                user_id=current_user.id,
                mess_id=mess_id
            )
            db.session.add(review)
            db.session.commit()
            flash('Review submitted successfully!', 'success')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    flash(f"Review Error: {error}", 'danger')

        return redirect(url_for('mess_detail', mess_id=mess_id))

    # 2. Edit Review
    @app.route('/reviews/edit/<int:review_id>', methods=['GET', 'POST'])
    @login_required
    def edit_review(review_id):
        review = Review.query.get_or_404(review_id)
        if review.user_id != current_user.id:
            flash('Access Denied. You can only edit your own reviews.', 'danger')
            return redirect(url_for('home'))

        form = ReviewForm()
        if form.validate_on_submit():
            review.rating = int(form.rating.data)
            review.comment = form.comment.data.strip()
            db.session.commit()
            flash('Review updated successfully!', 'success')
            return redirect(url_for('mess_detail', mess_id=review.mess_id))
            
        elif request.method == 'GET':
            form.rating.data = str(review.rating)
            form.comment.data = review.comment

        return render_template('edit_review.html', form=form, review=review)

    # 3. Delete Review
    @app.route('/reviews/delete/<int:review_id>')
    @login_required
    def delete_review(review_id):
        review = Review.query.get_or_404(review_id)
        
        if review.user_id != current_user.id and current_user.role != 'admin':
            flash('Access Denied. You do not have permissions to delete this review.', 'danger')
            return redirect(url_for('home'))
        
        mess_id = review.mess_id
        db.session.delete(review)
        db.session.commit()
        
        flash('Review deleted successfully.', 'success')
        
        if current_user.role == 'admin':
            return redirect(url_for('admin_reviews'))
        return redirect(url_for('mess_detail', mess_id=mess_id))


    # --- Booking System Routes ---

    # 1. 1-Day Meal Booking
    @app.route('/messes/<int:mess_id>/book_daily', methods=['POST'])
    @login_required
    def book_daily(mess_id):
        if current_user.role != 'user':
            flash('Only student/regular accounts can book daily meals.', 'danger')
            return redirect(url_for('mess_detail', mess_id=mess_id))
            
        mess = Mess.query.get_or_404(mess_id)
        if mess.status != 'approved':
            abort(403)
            
        # Check delivery choice
        wants_delivery = request.form.get('delivery') == 'yes'
        amount = mess.price_per_plate
        if wants_delivery and mess.has_delivery:
            amount += mess.delivery_charge
            
        now = datetime.utcnow()
        booking = Booking(
            user_id=current_user.id,
            mess_id=mess_id,
            booking_type='daily',
            amount_paid=amount,
            has_delivery=wants_delivery,
            start_date=now,
            end_date=now + timedelta(days=1)
        )
        db.session.add(booking)
        db.session.commit()
        
        flash(f"Successfully booked a 1-day meal at '{mess.name}'! Total Paid: ₹{amount:.0f}.", 'success')
        return redirect(url_for('user_dashboard'))

    # 2. Monthly Subscription Booking
    @app.route('/messes/<int:mess_id>/subscribe_monthly', methods=['POST'])
    @login_required
    def subscribe_monthly(mess_id):
        if current_user.role != 'user':
            flash('Only student/regular accounts can subscribe to messes.', 'danger')
            return redirect(url_for('mess_detail', mess_id=mess_id))
            
        mess = Mess.query.get_or_404(mess_id)
        if mess.status != 'approved':
            abort(403)
            
        # Select price based on user gender
        amount = mess.price_girls if current_user.gender == 'female' else mess.price_boys
        
        now = datetime.utcnow()
        booking = Booking(
            user_id=current_user.id,
            mess_id=mess_id,
            booking_type='monthly',
            amount_paid=amount,
            has_delivery=False,
            start_date=now,
            end_date=now + timedelta(days=30)
        )
        
        # In case their account was deactivated previously, ensure it's marked active on successful purchase
        current_user.is_active = True
        
        db.session.add(booking)
        db.session.commit()
        
        flash(f"Successfully subscribed to monthly package at '{mess.name}'! Total Paid: ₹{amount:.0f}.", 'success')
        return redirect(url_for('user_dashboard'))


    # --- Owner Protected Routes ---

    # 1. Owner Dashboard
    @app.route('/owner/dashboard')
    @owner_required
    def owner_dashboard():
        messes = Mess.query.filter_by(owner_id=current_user.id).all()
        return render_template('owner/dashboard.html', messes=messes)

    # 2. Owner Messes List View
    @app.route('/owner/messes')
    @owner_required
    def owner_messes():
        messes = Mess.query.filter_by(owner_id=current_user.id).all()
        return render_template('owner/messes.html', messes=messes)

    # 3. Add Mess Route
    @app.route('/owner/messes/add', methods=['GET', 'POST'])
    @owner_required
    def owner_add_mess():
        form = MessForm()
        if form.validate_on_submit():
            filename = 'default_mess.jpg'
            
            if form.image.data:
                file = form.image.data
                if allowed_file(file.filename):
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    timestamp = int(datetime.utcnow().timestamp())
                    filename = f"owner_{current_user.id}_{timestamp}.{ext}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                else:
                    flash('Invalid image format.', 'danger')
                    return render_template('owner/add_mess.html', form=form)

            mess = Mess(
                name=form.name.data.strip(),
                description=form.description.data.strip(),
                address=form.address.data.strip(),
                location=form.location.data.strip(),
                price_boys=float(form.price_boys.data),
                price_girls=float(form.price_girls.data),
                price_per_plate=float(form.price_per_plate.data),
                has_delivery=form.has_delivery.data,
                delivery_charge=float(form.delivery_charge.data or 0.0),
                contact=form.contact.data.strip(),
                menu=form.menu.data.strip(),
                image=filename,
                status='pending',
                owner_id=current_user.id
            )
            
            db.session.add(mess)
            db.session.commit()
            
            flash('Mess added successfully! Awaiting admin approval.', 'success')
            return redirect(url_for('owner_dashboard'))

        return render_template('owner/add_mess.html', form=form)

    # 4. Edit Mess Route
    @app.route('/owner/messes/<int:mess_id>/edit', methods=['GET', 'POST'])
    @owner_required
    def owner_edit_mess(mess_id):
        mess = Mess.query.get_or_404(mess_id)
        
        if mess.owner_id != current_user.id:
            flash('Access Denied. You cannot modify messes owned by other providers.', 'danger')
            return redirect(url_for('owner_dashboard'))

        form = MessForm()
        if form.validate_on_submit():
            mess.name = form.name.data.strip()
            mess.description = form.description.data.strip()
            mess.address = form.address.data.strip()
            mess.location = form.location.data.strip()
            mess.price_boys = float(form.price_boys.data)
            mess.price_girls = float(form.price_girls.data)
            mess.price_per_plate = float(form.price_per_plate.data)
            mess.has_delivery = form.has_delivery.data
            mess.delivery_charge = float(form.delivery_charge.data or 0.0)
            mess.contact = form.contact.data.strip()
            mess.menu = form.menu.data.strip()
            
            if form.image.data:
                file = form.image.data
                if allowed_file(file.filename):
                    if mess.image and mess.image != 'default_mess.jpg':
                        old_filepath = os.path.join(app.config['UPLOAD_FOLDER'], mess.image)
                        if os.path.exists(old_filepath):
                            try:
                                os.remove(old_filepath)
                            except OSError:
                                pass
                    
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    timestamp = int(datetime.utcnow().timestamp())
                    filename = f"owner_{current_user.id}_{timestamp}.{ext}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    mess.image = filename
                else:
                    flash('Invalid image format.', 'danger')
                    return render_template('owner/edit_mess.html', form=form, mess=mess)

            db.session.commit()
            flash('Mess updated successfully!', 'success')
            return redirect(url_for('owner_dashboard'))

        elif request.method == 'GET':
            form.name.data = mess.name
            form.description.data = mess.description
            form.address.data = mess.address
            form.location.data = mess.location
            form.price_boys.data = mess.price_boys
            form.price_girls.data = mess.price_girls
            form.price_per_plate.data = mess.price_per_plate
            form.has_delivery.data = mess.has_delivery
            form.delivery_charge.data = mess.delivery_charge
            form.contact.data = mess.contact
            form.menu.data = mess.menu

        return render_template('owner/edit_mess.html', form=form, mess=mess)

    # 5. Delete Mess Route
    @app.route('/owner/messes/<int:mess_id>/delete')
    @owner_required
    def owner_delete_mess(mess_id):
        mess = Mess.query.get_or_404(mess_id)
        if mess.owner_id != current_user.id:
            flash('Access Denied. You cannot delete messes owned by other providers.', 'danger')
            return redirect(url_for('owner_dashboard'))

        if mess.image and mess.image != 'default_mess.jpg':
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], mess.image)
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except OSError:
                    pass

        db.session.delete(mess)
        db.session.commit()
        
        flash('Mess service deleted successfully.', 'success')
        return redirect(url_for('owner_dashboard'))


    # --- Admin Protected Routes ---

    # 1. Admin Dashboard
    @app.route('/admin/dashboard')
    @admin_required
    def admin_dashboard():
        stats = {
            'total_users': User.query.filter_by(role='user').count(),
            'total_owners': User.query.filter_by(role='owner').count(),
            'total_messes': Mess.query.count(),
            'pending_messes': Mess.query.filter_by(status='pending').count(),
            'total_reviews': Review.query.count()
        }
        
        pending_list = Mess.query.filter_by(status='pending').order_by(Mess.created_at.desc()).all()
        return render_template('admin/dashboard.html', stats=stats, pending_list=pending_list)

    # 2. Admin Users Moderation
    @app.route('/admin/users')
    @admin_required
    def admin_users():
        users = User.query.order_by(User.role.asc(), User.created_at.desc()).all()
        return render_template('admin/users.html', users=users)

    # 3. Toggle User Active Status
    @app.route('/admin/users/<int:user_id>/toggle')
    @admin_required
    def admin_toggle_user(user_id):
        user = User.query.get_or_404(user_id)
        
        if user.id == current_user.id or user.role == 'admin':
            flash('Deactivation of admin accounts is restricted.', 'danger')
            return redirect(url_for('admin_users'))
            
        user.is_active = not user.is_active
        db.session.commit()
        
        status_str = "activated" if user.is_active else "deactivated"
        flash(f"User account {user.email} has been {status_str} successfully.", 'success')
        return redirect(url_for('admin_users'))

    # 4. Admin Mess Management
    @app.route('/admin/messes')
    @admin_required
    def admin_messes():
        status_param = request.args.get('status', '').strip()
        if status_param == 'pending':
            messes = Mess.query.filter_by(status='pending').order_by(Mess.created_at.desc()).all()
        else:
            messes = Mess.query.order_by(Mess.status.asc(), Mess.created_at.desc()).all()
            
        return render_template('admin/messes.html', messes=messes)

    # 5. Approve Mess Route
    @app.route('/admin/messes/<int:mess_id>/approve')
    @admin_required
    def admin_approve_mess(mess_id):
        mess = Mess.query.get_or_404(mess_id)
        mess.status = 'approved'
        db.session.commit()
        
        flash(f"Mess '{mess.name}' has been approved and is now public.", 'success')
        
        next_url = request.referrer
        if next_url and 'dashboard' in next_url:
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('admin_messes', status='pending'))

    # 6. Reject Mess Route
    @app.route('/admin/messes/<int:mess_id>/reject')
    @admin_required
    def admin_reject_mess(mess_id):
        mess = Mess.query.get_or_404(mess_id)
        mess.status = 'rejected'
        db.session.commit()
        
        flash(f"Mess '{mess.name}' status set to rejected.", 'warning')
        
        next_url = request.referrer
        if next_url and 'dashboard' in next_url:
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('admin_messes'))

    # 7. Admin Edit Mess (Reuses owner edit template since it's identical)
    @app.route('/admin/messes/<int:mess_id>/edit', methods=['GET', 'POST'])
    @admin_required
    def admin_edit_mess(mess_id):
        mess = Mess.query.get_or_404(mess_id)
        form = MessForm()
        if form.validate_on_submit():
            mess.name = form.name.data.strip()
            mess.description = form.description.data.strip()
            mess.address = form.address.data.strip()
            mess.location = form.location.data.strip()
            mess.price_boys = float(form.price_boys.data)
            mess.price_girls = float(form.price_girls.data)
            mess.price_per_plate = float(form.price_per_plate.data)
            mess.has_delivery = form.has_delivery.data
            mess.delivery_charge = float(form.delivery_charge.data or 0.0)
            mess.contact = form.contact.data.strip()
            mess.menu = form.menu.data.strip()
            
            if form.image.data:
                file = form.image.data
                if allowed_file(file.filename):
                    if mess.image and mess.image != 'default_mess.jpg':
                        old_path = os.path.join(app.config['UPLOAD_FOLDER'], mess.image)
                        if os.path.exists(old_path):
                            try:
                                os.remove(old_path)
                            except OSError:
                                pass
                    
                    ext = file.filename.rsplit('.', 1)[1].lower()
                    timestamp = int(datetime.utcnow().timestamp())
                    filename = f"admin_{timestamp}.{ext}"
                    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(filepath)
                    mess.image = filename
            
            db.session.commit()
            flash('Mess details updated successfully by administrator.', 'success')
            return redirect(url_for('admin_messes'))

        elif request.method == 'GET':
            form.name.data = mess.name
            form.description.data = mess.description
            form.address.data = mess.address
            form.location.data = mess.location
            form.price_boys.data = mess.price_boys
            form.price_girls.data = mess.price_girls
            form.price_per_plate.data = mess.price_per_plate
            form.has_delivery.data = mess.has_delivery
            form.delivery_charge.data = mess.delivery_charge
            form.contact.data = mess.contact
            form.menu.data = mess.menu

        return render_template('owner/edit_mess.html', form=form, mess=mess)

    # 8. Admin Delete Mess Route
    @app.route('/admin/messes/<int:mess_id>/delete')
    @admin_required
    def admin_delete_mess(mess_id):
        mess = Mess.query.get_or_404(mess_id)
        if mess.image and mess.image != 'default_mess.jpg':
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], mess.image)
            if os.path.exists(filepath):
                try:
                    os.remove(filepath)
                except OSError:
                    pass
                    
        db.session.delete(mess)
        db.session.commit()
        
        flash('Mess deleted successfully by administrator.', 'success')
        return redirect(url_for('admin_messes'))

    # 9. Admin Reviews Moderation Panel
    @app.route('/admin/reviews')
    @admin_required
    def admin_reviews():
        reviews = Review.query.order_by(Review.created_at.desc()).all()
        return render_template('admin/reviews.html', reviews=reviews)


    return app

if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        db.create_all()
        
    print("FindMyMess Application Started Successfully!")
    print("Database tables validated.")
    app.run(debug=True, host='0.0.0.0', port=5000)
