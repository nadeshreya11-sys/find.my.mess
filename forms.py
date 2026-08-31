from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, PasswordField, SelectField, TextAreaField, FloatField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, NumberRange, ValidationError

class RegistrationForm(FlaskForm):
    name = StringField('Full Name', validators=[
        DataRequired(message="Name cannot be empty"),
        Length(min=2, max=100, message="Name must be between 2 and 100 characters")
    ])
    email = StringField('Email Address', validators=[
        DataRequired(message="Email is required"),
        Email(message="Enter a valid email address")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required"),
        Length(min=6, message="Password must be at least 6 characters long")
    ])
    phone = StringField('Phone Number', validators=[
        DataRequired(message="Phone number is required"),
        Length(min=10, max=15, message="Phone number must be between 10 and 15 digits")
    ])
    gender = SelectField('Gender', choices=[
        ('male', 'Male'),
        ('female', 'Female')
    ], validators=[DataRequired()])
    role = SelectField('Register As', choices=[
        ('user', 'Student / Customer'),
        ('owner', 'Mess Owner')
    ], validators=[DataRequired()])
    submit = SubmitField('Sign Up')

    # Custom validator to check if email is unique
    def validate_email(self, email):
        from models import User
        user = User.query.filter_by(email=email.data.lower()).first()
        if user:
            raise ValidationError('This email address is already registered.')


class LoginForm(FlaskForm):
    email = StringField('Email Address', validators=[
        DataRequired(message="Email is required"),
        Email(message="Enter a valid email address")
    ])
    password = PasswordField('Password', validators=[
        DataRequired(message="Password is required")
    ])
    submit = SubmitField('Login')


class ProfileForm(FlaskForm):
    name = StringField('Full Name', validators=[
        DataRequired(message="Name cannot be empty"),
        Length(min=2, max=100, message="Name must be between 2 and 100 characters")
    ])
    phone = StringField('Phone Number', validators=[
        DataRequired(message="Phone number is required"),
        Length(min=10, max=15, message="Phone number must be between 10 and 15 digits")
    ])
    submit = SubmitField('Update Profile')


class MessForm(FlaskForm):
    name = StringField('Mess Name', validators=[
        DataRequired(message="Mess name is required"),
        Length(max=100, message="Name cannot exceed 100 characters")
    ])
    description = TextAreaField('Description', validators=[
        DataRequired(message="Please provide a description of the mess")
    ])
    address = StringField('Street Address', validators=[
        DataRequired(message="Address is required"),
        Length(max=255, message="Address cannot exceed 255 characters")
    ])
    location = StringField('Location / City Area', validators=[
        DataRequired(message="Location area is required (e.g., Near Campus, Downtown)"),
        Length(max=100, message="Location cannot exceed 100 characters")
    ])
    
    # Updated pricing fields
    price_boys = FloatField('Monthly Price for Boys (₹)', validators=[
        DataRequired(message="Monthly price for boys is required"),
        NumberRange(min=0, message="Price must be a positive number")
    ])
    price_girls = FloatField('Monthly Price for Girls (₹)', validators=[
        DataRequired(message="Monthly price for girls is required"),
        NumberRange(min=0, message="Price must be a positive number")
    ])
    price_per_plate = FloatField('Per Plate Price (₹)', validators=[
        DataRequired(message="Per plate price is required"),
        NumberRange(min=0, message="Price must be a positive number")
    ])
    
    # Home delivery fields
    has_delivery = BooleanField('Offers Home Delivery')
    delivery_charge = FloatField('Delivery Charge per Meal (₹)', default=0.0, validators=[
        NumberRange(min=0, message="Delivery charge must be a positive number")
    ])
    
    contact = StringField('Contact Number', validators=[
        DataRequired(message="Contact number is required"),
        Length(min=10, max=15, message="Contact must be between 10 and 15 digits")
    ])
    menu = TextAreaField('Menu details (Weekly/Special Items)', validators=[
        DataRequired(message="Please enter the menu details")
    ])
    image = FileField('Mess Image', validators=[
        FileAllowed(['jpg', 'png', 'jpeg', 'gif'], 'Only images (jpg, png, jpeg, gif) are allowed!')
    ])
    submit = SubmitField('Submit Mess')


class ReviewForm(FlaskForm):
    rating = SelectField('Rating (Stars)', choices=[
        ('5', '⭐⭐⭐⭐⭐ (5 Stars)'),
        ('4', '⭐⭐⭐⭐ (4 Stars)'),
        ('3', '⭐⭐⭐ (3 Stars)'),
        ('2', '⭐⭐ (2 Stars)'),
        ('1', '⭐ (1 Star)')
    ], validators=[DataRequired()])
    comment = TextAreaField('Review Comment', validators=[
        DataRequired(message="Please write a comment for your review")
    ])
    submit = SubmitField('Submit Review')
