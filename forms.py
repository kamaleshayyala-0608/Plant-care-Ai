from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField, FloatField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, NumberRange
from models import User

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    farm_location = StringField('Farm Location', validators=[DataRequired()])
    submit = SubmitField('Sign Up')
    
    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('That username is taken. Please choose a different one.')
    
    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('That email is taken. Please choose a different one.')

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

class CropDiseaseForm(FlaskForm):
    crop_type = SelectField('Crop Type', choices=[
        ('tomato', 'Tomato'),
        ('potato', 'Potato'),
        ('corn', 'Corn'),
        ('apple', 'Apple'),
        ('grape', 'Grape'),
        ('rice', 'Rice'),
        ('wheat', 'Wheat'),
        ('cotton', 'Cotton')
    ], validators=[DataRequired()])
    image = FileField('Upload Image', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')
    ])
    submit = SubmitField('Detect Disease')

class SoilAnalysisForm(FlaskForm):
    image = FileField('Upload Soil Image', validators=[
        FileRequired(),
        FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')
    ])
    submit = SubmitField('Analyze Soil')

class CropRecommendationForm(FlaskForm):
    nitrogen = FloatField('Nitrogen (N) - mg/kg', validators=[
        DataRequired(),
        NumberRange(min=0, max=150)
    ])
    phosphorus = FloatField('Phosphorus (P) - mg/kg', validators=[
        DataRequired(),
        NumberRange(min=0, max=150)
    ])
    potassium = FloatField('Potassium (K) - mg/kg', validators=[
        DataRequired(),
        NumberRange(min=0, max=210)
    ])
    ph = FloatField('pH value', validators=[
        DataRequired(),
        NumberRange(min=0, max=14)
    ])
    temperature = FloatField('Temperature (°C)', validators=[
        DataRequired(),
        NumberRange(min=-5, max=50)
    ])
    humidity = FloatField('Humidity (%)', validators=[
        DataRequired(),
        NumberRange(min=0, max=100)
    ])
    rainfall = FloatField('Rainfall (mm)', validators=[
        DataRequired(),
        NumberRange(min=0, max=3000)
    ])
    submit = SubmitField('Get Recommendation')

class FertilizerRecommendationForm(FlaskForm):
    crop_type = SelectField('Crop Type', choices=[
        ('tomato', 'Tomato'),
        ('potato', 'Potato'),
        ('corn', 'Corn'),
        ('rice', 'Rice'),
        ('wheat', 'Wheat'),
        ('cotton', 'Cotton')
    ], validators=[DataRequired()])
    soil_type = SelectField('Soil Type', choices=[
        ('alluvial', 'Alluvial'),
        ('black', 'Black'),
        ('clay', 'Clay'),
        ('red', 'Red')
    ], validators=[DataRequired()])
    nitrogen = FloatField('Nitrogen (N) - mg/kg', validators=[
        DataRequired(),
        NumberRange(min=0, max=150)
    ])
    phosphorus = FloatField('Phosphorus (P) - mg/kg', validators=[
        DataRequired(),
        NumberRange(min=0, max=150)
    ])
    potassium = FloatField('Potassium (K) - mg/kg', validators=[
        DataRequired(),
        NumberRange(min=0, max=210)
    ])
    submit = SubmitField('Get Fertilizer Recommendation')