import os
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import LoginManager, UserMixin, login_user, current_user, logout_user, login_required
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, SelectField, FloatField, FileField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
import json
import random
from datetime import datetime

# Create Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'f8e9a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///plantcare.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
csrf = CSRFProtect(app)

# Mock services
def detect_disease(image_path, crop_type):
    """Mock function to detect plant diseases"""
    diseases = {
        "tomato": ["Early Blight", "Late Blight", "Leaf Mold", "Healthy"],
        "potato": ["Early Blight", "Late Blight", "Black Rot", "Healthy"],
        "corn": ["Gray Leaf Spot", "Common Rust", "Northern Leaf Blight", "Healthy"],
        "rice": ["Brown Spot", "Leaf Blast", "Bacterial Blight", "Healthy"]
    }
    
    disease = random.choice(diseases.get(crop_type, ["Healthy", "Unknown Disease"]))
    confidence = random.uniform(0.7, 0.99)
    
    treatments = {
        "Early Blight": "Apply copper-based fungicides. Remove infected leaves.",
        "Late Blight": "Apply fungicides containing chlorothalonil or mancozeb.",
        "Leaf Mold": "Improve air circulation and apply fungicide.",
        "Gray Leaf Spot": "Rotate crops and apply fungicide treatments.",
        "Common Rust": "Apply sulfur or copper-based fungicides.",
        "Northern Leaf Blight": "Use resistant varieties and apply fungicides.",
        "Brown Spot": "Use balanced fertilization and fungicides.",
        "Leaf Blast": "Apply propiconazole or tricyclazole.",
        "Bacterial Blight": "Use copper-based bactericides.",
        "Black Rot": "Remove infected plants and apply copper fungicides."
    }
    
    prevention = {
        "Early Blight": "Maintain proper plant spacing. Avoid overhead watering.",
        "Late Blight": "Plant resistant varieties. Avoid overhead irrigation.",
        "Leaf Mold": "Ensure good air circulation. Avoid high humidity.",
        "Gray Leaf Spot": "Crop rotation. Remove crop debris after harvest.",
        "Common Rust": "Plant resistant varieties. Early planting.",
        "Northern Leaf Blight": "Crop rotation. Remove infected debris.",
        "Brown Spot": "Use certified seeds. Balanced fertilization.",
        "Leaf Blast": "Use resistant varieties. Avoid excess nitrogen.",
        "Bacterial Blight": "Use disease-free seeds. Proper field drainage.",
        "Black Rot": "Use certified seed potatoes. Crop rotation."
    }
    
    return {
        "disease": disease,
        "confidence": confidence,
        "treatment": treatments.get(disease, "Consult a plant pathologist for specific treatment."),
        "prevention": prevention.get(disease, "Practice good crop rotation and field sanitation.")
    }

def classify_soil(image_path):
    """Mock function to classify soil types"""
    soil_types = ["Clay", "Sandy", "Loamy", "Silty", "Peaty", "Chalky", "Alluvial"]
    soil_type = random.choice(soil_types)
    
    characteristics = {
        "Clay": "Heavy, sticky when wet, hard when dry. High in nutrients but poor drainage.",
        "Sandy": "Light, warm, dry, low in nutrients, acidic, and low water retention.",
        "Loamy": "Perfect balance of sand, silt, and clay. Fertile, well-drained, and moisture-retentive.",
        "Silty": "Fertile, light, moisture-retentive soil with good drainage.",
        "Peaty": "Dark, acidic, high in organic matter, retains moisture well.",
        "Chalky": "Alkaline, stony, free-draining, and can be nutrient deficient.",
        "Alluvial": "Fertile soil deposited by rivers, typically rich in minerals."
    }
    
    ph_levels = {
        "Clay": random.uniform(5.5, 7.0),
        "Sandy": random.uniform(5.0, 6.5),
        "Loamy": random.uniform(6.0, 7.0),
        "Silty": random.uniform(6.0, 7.0),
        "Peaty": random.uniform(4.0, 5.5),
        "Chalky": random.uniform(7.0, 8.5),
        "Alluvial": random.uniform(6.5, 7.5)
    }
    
    suitable_crops = {
        "Clay": ["Rice", "Wheat", "Cabbage", "Broccoli", "Brussels Sprouts"],
        "Sandy": ["Carrots", "Radishes", "Potatoes", "Lettuce", "Strawberries"],
        "Loamy": ["Tomatoes", "Corn", "Peppers", "Beans", "Cucumbers"],
        "Silty": ["Roses", "Shrubs", "Climbers", "Perennials", "Vegetables"],
        "Peaty": ["Blueberries", "Cranberries", "Rhododendrons", "Azaleas", "Heathers"],
        "Chalky": ["Spinach", "Beets", "Sweet Corn", "Cabbage", "Lavender"],
        "Alluvial": ["Sugarcane", "Jute", "Rice", "Wheat", "Maize"]
    }
    
    return {
        "soil_type": soil_type,
        "characteristics": characteristics.get(soil_type, "Unknown characteristics"),
        "ph_level": ph_levels.get(soil_type, random.uniform(5.5, 7.5)),
        "suitable_crops": suitable_crops.get(soil_type, ["Consult local agricultural extension for recommendations"]),
        "recommendations": f"This {soil_type} soil is best managed with appropriate irrigation and fertilization techniques."
    }

def recommend_crop(n, p, k, temperature, humidity, ph, rainfall):
    """Mock function to recommend crops based on soil and environmental parameters"""
    crops = [
        "Rice", "Maize", "Chickpea", "Kidney Beans", "Pigeon Peas",
        "Moth Beans", "Mung Bean", "Black Gram", "Lentil", "Pomegranate",
        "Banana", "Mango", "Grapes", "Watermelon", "Muskmelon", "Apple",
        "Orange", "Papaya", "Coconut", "Cotton", "Jute", "Coffee"
    ]
    
    # Select 1-3 crops as recommendations
    num_recommendations = random.randint(1, 3)
    recommended_crops = random.sample(crops, num_recommendations)
    
    results = []
    for crop in recommended_crops:
        suitability = random.uniform(0.7, 0.99)
        optimal_conditions = {
            "N": round(random.uniform(max(0, n-20), n+20), 2),
            "P": round(random.uniform(max(0, p-20), p+20), 2),
            "K": round(random.uniform(max(0, k-20), k+20), 2),
            "temperature": round(random.uniform(max(10, temperature-5), min(40, temperature+5)), 2),
            "humidity": round(random.uniform(max(30, humidity-10), min(90, humidity+10)), 2),
            "ph": round(random.uniform(max(4, ph-1), min(9, ph+1)), 2),
            "rainfall": round(random.uniform(max(50, rainfall-100), rainfall+100), 2)
        }
        
        results.append({
            "crop": crop,
            "suitability": suitability,
            "optimal_conditions": optimal_conditions
        })
    
    return results

def recommend_fertilizer(crop_type, soil_type, n, p, k):
    """Mock function to recommend fertilizers based on crop, soil, and nutrient levels"""
    fertilizers = [
        {"name": "Urea", "primary_nutrient": "N", "description": "High nitrogen fertilizer for leafy growth"},
        {"name": "DAP (Diammonium Phosphate)", "primary_nutrient": "P", "description": "High phosphorus fertilizer for root development"},
        {"name": "MOP (Muriate of Potash)", "primary_nutrient": "K", "description": "High potassium fertilizer for overall plant health"},
        {"name": "NPK 10-26-26", "primary_nutrient": "Balanced", "description": "Balanced fertilizer with emphasis on P and K"},
        {"name": "NPK 17-17-17", "primary_nutrient": "Balanced", "description": "Perfectly balanced fertilizer for general use"},
        {"name": "Calcium Nitrate", "primary_nutrient": "Ca+N", "description": "Provides calcium and nitrogen for fruit development"},
        {"name": "Ammonium Sulfate", "primary_nutrient": "N+S", "description": "Provides nitrogen and sulfur, good for acidic soils"}
    ]
    
    # Determine deficiencies
    deficiencies = []
    if n < 40: deficiencies.append("N")
    if p < 30: deficiencies.append("P")
    if k < 30: deficiencies.append("K")
    
    # If no clear deficiencies, recommend based on crop type
    if not deficiencies:
        if crop_type in ["Rice", "Maize", "Wheat"]:
            deficiencies.append("N")
        elif crop_type in ["Potato", "Tomato", "Onion"]:
            deficiencies.append("P")
        elif crop_type in ["Banana", "Citrus", "Grapes"]:
            deficiencies.append("K")
        else:
            deficiencies.append(random.choice(["N", "P", "K", "Balanced"]))
    
    # Select fertilizer based on primary deficiency
    suitable_fertilizers = []
    for fert in fertilizers:
        if any(d in fert["primary_nutrient"] for d in deficiencies) or "Balanced" in fert["primary_nutrient"]:
            suitable_fertilizers.append(fert)
    
    if not suitable_fertilizers:
        suitable_fertilizers = fertilizers  # Fallback to all fertilizers
    
    recommended = random.choice(suitable_fertilizers)
    
    # Generate application method based on soil type
    application_methods = {
        "Clay": "Apply in small, frequent doses to prevent runoff. Consider split applications.",
        "Sandy": "Apply in small, frequent doses to prevent leaching. Incorporate into soil.",
        "Loamy": "Standard application methods work well. Follow package instructions.",
        "Silty": "Apply evenly and incorporate lightly into soil.",
        "Peaty": "Reduce application rates as organic matter already provides nutrients.",
        "Chalky": "Use acidifying fertilizers where possible. Apply in small, frequent doses.",
        "Alluvial": "Standard application methods work well. Follow package instructions."
    }
    
    # Generate weather-based adjustments
    weather_adjustments = [
        "Reduce application rates during heavy rainfall periods to prevent runoff and leaching.",
        "Increase frequency but reduce amount during hot, dry periods.",
        "Apply after light rain or irrigation for best absorption.",
        "Avoid application before heavy rain forecasts.",
        "Consider foliar application during drought conditions for faster uptake."
    ]
    
    return {
        "fertilizer": recommended["name"],
        "description": recommended["description"],
        "application_method": application_methods.get(soil_type, "Apply according to package instructions, adjusting for your specific soil conditions."),
        "dosage": f"{random.randint(2, 5)} kg per acre, applied {random.choice(['weekly', 'bi-weekly', 'monthly'])}",
        "weather_adjustment": random.choice(weather_adjustments),
        "notes": f"Best suited for {crop_type} in {soil_type} soil with current nutrient levels."
    }

def get_weather_data(location):
    """Mock function to get weather data for a location"""
    conditions = ["Sunny", "Partly Cloudy", "Cloudy", "Light Rain", "Heavy Rain", "Thunderstorm", "Foggy", "Windy"]
    icons = {
        "Sunny": "sun",
        "Partly Cloudy": "cloud-sun",
        "Cloudy": "cloud",
        "Light Rain": "cloud-rain",
        "Heavy Rain": "cloud-showers-heavy",
        "Thunderstorm": "bolt",
        "Foggy": "smog",
        "Windy": "wind"
    }
    
    condition = random.choice(conditions)
    
    return {
        "location": location,
        "temperature": round(random.uniform(15, 35), 1),
        "humidity": round(random.uniform(30, 90), 1),
        "rainfall": round(random.uniform(0, 50), 1),
        "wind_speed": round(random.uniform(0, 30), 1),
        "condition": condition,
        "icon": icons.get(condition, "question"),
        "api_key": "mock_api_key_for_demo_purposes"
    }

# User model
class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    farm_location = db.Column(db.String(100), nullable=True)
    date_joined = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"User('{self.username}', '{self.email}')"

# CropHistory model
class CropHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    crop_type = db.Column(db.String(50), nullable=False)
    disease = db.Column(db.String(100), nullable=True)
    confidence = db.Column(db.Float, nullable=True)
    date_detected = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"CropHistory('{self.crop_type}', '{self.disease}')"

# SoilReport model
class SoilReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    soil_type = db.Column(db.String(50), nullable=False)
    ph_level = db.Column(db.Float, nullable=True)
    date_analyzed = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"SoilReport('{self.soil_type}', '{self.ph_level}')"

# Forms
class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    farm_location = StringField('Farm Location', validators=[DataRequired()])
    submit = SubmitField('Sign Up')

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
        ('rice', 'Rice')
    ], validators=[DataRequired()])
    image = FileField('Upload Image', validators=[DataRequired()])
    submit = SubmitField('Detect Disease')

class SoilAnalysisForm(FlaskForm):
    image = FileField('Upload Soil Image', validators=[DataRequired()])
    submit = SubmitField('Analyze Soil')

class CropRecommendationForm(FlaskForm):
    nitrogen = FloatField('Nitrogen (N)', validators=[DataRequired()])
    phosphorus = FloatField('Phosphorus (P)', validators=[DataRequired()])
    potassium = FloatField('Potassium (K)', validators=[DataRequired()])
    temperature = FloatField('Temperature (°C)', validators=[DataRequired()])
    humidity = FloatField('Humidity (%)', validators=[DataRequired()])
    ph = FloatField('pH', validators=[DataRequired()])
    rainfall = FloatField('Rainfall (mm)', validators=[DataRequired()])
    submit = SubmitField('Get Recommendations')

class FertilizerRecommendationForm(FlaskForm):
    crop_type = SelectField('Crop Type', choices=[
        ('rice', 'Rice'), 
        ('maize', 'Maize'), 
        ('wheat', 'Wheat'),
        ('potato', 'Potato'),
        ('tomato', 'Tomato'),
        ('cotton', 'Cotton')
    ], validators=[DataRequired()])
    soil_type = SelectField('Soil Type', choices=[
        ('clay', 'Clay'), 
        ('sandy', 'Sandy'), 
        ('loamy', 'Loamy'),
        ('silty', 'Silty'),
        ('peaty', 'Peaty'),
        ('chalky', 'Chalky'),
        ('alluvial', 'Alluvial')
    ], validators=[DataRequired()])
    nitrogen = FloatField('Nitrogen (N)', validators=[DataRequired()])
    phosphorus = FloatField('Phosphorus (P)', validators=[DataRequired()])
    potassium = FloatField('Potassium (K)', validators=[DataRequired()])
    submit = SubmitField('Get Fertilizer Recommendations')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create database tables
with app.app_context():
    db.create_all()

# Load language data
def load_language(lang_code):
    try:
        with open(f'static/languages/{lang_code}.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        # Default to English if language file not found
        with open('static/languages/en.json', 'r', encoding='utf-8') as f:
            return json.load(f)

# Routes
@app.route('/')
@app.route('/home')
def home():
    return render_template('index.html', title='Home')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(
            username=form.username.data,
            email=form.email.data,
            password=hashed_password,
            farm_location=form.farm_location.data
        )
        db.session.add(user)
        db.session.commit()
        flash('Your account has been created! You can now log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', title='Register', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard'))
        else:
            flash('Login unsuccessful. Please check email and password.', 'danger')
    
    return render_template('login.html', title='Login', form=form)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    # Mock data for dashboard
    stats = {
        'disease_detections': random.randint(5, 20),
        'soil_reports': random.randint(3, 15),
        'crop_recommendations': random.randint(2, 10),
        'fertilizer_guides': random.randint(1, 8)
    }
    
    # Mock crop history
    crop_history = []
    for i in range(3):
        crop_history.append({
            'crop_type': random.choice(['Tomato', 'Potato', 'Corn', 'Rice']),
            'disease': random.choice(['Healthy', 'Early Blight', 'Late Blight', 'Leaf Mold']),
            'confidence': round(random.uniform(0.7, 0.99), 2),
            'date_detected': datetime.now()
        })
    
    # Mock soil reports
    soil_reports = []
    soil_crops = {
        'Clay': 'Rice, Cabbage, Lettuce, Broccoli, Cauliflower',
        'Sandy': 'Carrots, Radishes, Potatoes, Lettuce, Strawberries',
        'Loamy': 'Tomatoes, Corn, Peppers, Cucumbers, Beans',
        'Silty': 'Wheat, Oats, Barley, Potatoes, Cabbage',
        'Peaty': 'Root vegetables, Salad greens, Brassicas, Legumes',
        'Chalky': 'Lavender, Lilac, Mock Orange, Pinks, Bearded Iris',
        'Alluvial': 'Rice, Wheat, Sugarcane, Jute, Vegetables'
    }
    for i in range(2):
        soil_type = random.choice(['Clay', 'Sandy', 'Loamy', 'Silty', 'Peaty', 'Chalky', 'Alluvial'])
        soil_reports.append({
            'soil_type': soil_type,
            'ph_level': round(random.uniform(5.5, 7.5), 1),
            'suitable_crops': soil_crops[soil_type],
            'date_created': datetime.now()
        })
    
    return render_template('dashboard.html', title='Dashboard', 
                          stats=stats, crop_history=crop_history, soil_reports=soil_reports)

@app.route('/disease-detection', methods=['GET', 'POST'])
@login_required
def disease_detection():
    form = CropDiseaseForm()
    
    if form.validate_on_submit():
        # Mock image processing
        result = detect_disease('mock_image_path', form.crop_type.data)
        
        # Save to history
        crop_history = CropHistory(
            user_id=current_user.id,
            crop_type=form.crop_type.data,
            disease=result['disease'],
            confidence=result['confidence']
        )
        db.session.add(crop_history)
        db.session.commit()
        
        return render_template('disease_detection.html', title='Disease Detection', 
                              form=form, result=result, image_preview=True)
    
    return render_template('disease_detection.html', title='Disease Detection', form=form)

@app.route('/soil-analysis', methods=['GET', 'POST'])
@login_required
def soil_analysis():
    form = SoilAnalysisForm()
    
    if form.validate_on_submit():
        # Mock image processing
        result = classify_soil('mock_image_path')
        
        # Save to history
        soil_report = SoilReport(
            user_id=current_user.id,
            soil_type=result['soil_type'],
            ph_level=result['ph_level']
        )
        db.session.add(soil_report)
        db.session.commit()
        
        return render_template('soil_analysis.html', title='Soil Analysis', 
                              form=form, result=result, image_preview=True)
    
    return render_template('soil_analysis.html', title='Soil Analysis', form=form)

@app.route('/crop-recommendation', methods=['GET', 'POST'])
@login_required
def crop_recommendation():
    form = CropRecommendationForm()
    
    if form.validate_on_submit():
        result = recommend_crop(
            form.nitrogen.data,
            form.phosphorus.data,
            form.potassium.data,
            form.temperature.data,
            form.humidity.data,
            form.ph.data,
            form.rainfall.data
        )
        
        return render_template('crop_recommendation.html', title='Crop Recommendation', 
                              form=form, results=result)
    
    return render_template('crop_recommendation.html', title='Crop Recommendation', form=form)

@app.route('/fertilizer-recommendation', methods=['GET', 'POST'])
@login_required
def fertilizer_recommendation():
    form = FertilizerRecommendationForm()
    
    if form.validate_on_submit():
        # Get weather data for the user's location
        weather = get_weather_data(current_user.farm_location)
        
        result = recommend_fertilizer(
            form.crop_type.data,
            form.soil_type.data,
            form.nitrogen.data,
            form.phosphorus.data,
            form.potassium.data
        )
        
        return render_template('fertilizer_recommendation.html', title='Fertilizer Recommendation', 
                              form=form, result=result, weather=weather)
    
    return render_template('fertilizer_recommendation.html', title='Fertilizer Recommendation', form=form)

@app.route('/change-language/<lang_code>')
def change_language(lang_code):
    session['language'] = lang_code
    return redirect(request.referrer or url_for('home'))

# Context processor for language
@app.context_processor
def inject_language():
    lang_code = session.get('language', 'en')
    return {'lang': load_language(lang_code), 'current_language': lang_code}

if __name__ == '__main__':
    app.run(debug=True)