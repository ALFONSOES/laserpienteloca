#!/usr/bin/env python3
"""
LaserPienteLoca 2.0 - Web Application with OAuth Authentication
A Flask web application with GitHub, Google, Microsoft authentication
"""

import os
import secrets
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, session, flash, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from authlib.integrations.flask_client import OAuth
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(16))

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'laserpienteloca.db')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', f'sqlite:///{db_path}')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
print(f"Database path: {db_path}")

# Initialize extensions
db = SQLAlchemy(app)
oauth = OAuth(app)

# User model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    avatar_url = db.Column(db.String(200))
    provider = db.Column(db.String(50), nullable=False)  # github, google, microsoft, email
    provider_id = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Game statistics
    high_score = db.Column(db.Integer, default=0)
    games_played = db.Column(db.Integer, default=0)
    total_time_played = db.Column(db.Integer, default=0)  # in seconds
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'avatar_url': self.avatar_url,
            'provider': self.provider,
            'high_score': self.high_score,
            'games_played': self.games_played,
            'total_time_played': self.total_time_played
        }

# OAuth configurations
github = oauth.register(
    name='github',
    client_id=os.getenv('GITHUB_CLIENT_ID'),
    client_secret=os.getenv('GITHUB_CLIENT_SECRET'),
    server_metadata_url='https://api.github.com/.well-known/oauth_authorization_server',
    client_kwargs={
        'scope': 'user:email'
    },
)

google = oauth.register(
    name='google',
    client_id=os.getenv('GOOGLE_CLIENT_ID'),
    client_secret=os.getenv('GOOGLE_CLIENT_SECRET'),
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    },
)

# Microsoft OAuth - Temporarily disabled
# microsoft = oauth.register(
#     name='microsoft',
#     client_id=os.getenv('MICROSOFT_CLIENT_ID'),
#     client_secret=os.getenv('MICROSOFT_CLIENT_SECRET'),
#     server_metadata_url='https://login.microsoftonline.com/common/v2.0/.well-known/openid_configuration',
#     client_kwargs={
#         'scope': 'openid email profile'
#     },
# )

# Routes
@app.route('/')
def index():
    """Home page"""
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login')
def login():
    """Login page with OAuth options"""
    return render_template('login.html')

@app.route('/auth/<provider>')
def auth(provider):
    """Initiate OAuth authentication"""
    if provider == 'github':
        client = github
    elif provider == 'google':
        client = google
    elif provider == 'microsoft':
        flash('Microsoft authentication temporarily disabled', 'warning')
        return redirect(url_for('login'))
        # client = microsoft
    else:
        flash('Invalid authentication provider', 'error')
        return redirect(url_for('login'))
    
    redirect_uri = url_for('auth_callback', provider=provider, _external=True)
    return client.authorize_redirect(redirect_uri)

@app.route('/auth/<provider>/callback')
def auth_callback(provider):
    """Handle OAuth callback"""
    if provider == 'github':
        client = github
    elif provider == 'google':
        client = google
    elif provider == 'microsoft':
        flash('Microsoft authentication temporarily disabled', 'warning')
        return redirect(url_for('login'))
    else:
        flash('Invalid authentication provider', 'error')
        return redirect(url_for('login'))
    
    try:
        token = client.authorize_access_token()
        
        if provider == 'github':
            # Get user info from GitHub
            resp = client.get('user', token=token)
            user_info = resp.json()
            
            # Get user email if not public
            emails_resp = client.get('user/emails', token=token)
            emails = emails_resp.json()
            primary_email = next((email['email'] for email in emails if email['primary']), user_info.get('email'))
            
            user_data = {
                'email': primary_email,
                'name': user_info.get('name') or user_info.get('login'),
                'avatar_url': user_info.get('avatar_url'),
                'provider': 'github',
                'provider_id': str(user_info.get('id'))
            }
            
        elif provider == 'google':
            # Get user info from Google
            user_info = token.get('userinfo')
            if not user_info:
                resp = client.get('userinfo', token=token)
                user_info = resp.json()
            
            user_data = {
                'email': user_info.get('email'),
                'name': user_info.get('name'),
                'avatar_url': user_info.get('picture'),
                'provider': 'google',
                'provider_id': user_info.get('sub')
            }
        
        # Save or update user in database
        user = User.query.filter_by(email=user_data['email']).first()
        if not user:
            user = User(
                email=user_data['email'],
                name=user_data['name'],
                avatar_url=user_data['avatar_url'],
                provider=user_data['provider'],
                provider_id=user_data['provider_id']
            )
            db.session.add(user)
        else:
            # Update last login
            user.last_login = datetime.utcnow()
        
        db.session.commit()
        
        # Store user in session
        session['user'] = user.to_dict()
        flash(f'Successfully logged in with {provider.title()}!', 'success')
        
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        flash(f'Authentication failed: {str(e)}', 'error')
        return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    if 'user' not in session:
        flash('Please log in to access the dashboard', 'warning')
        return redirect(url_for('login'))
    
    user_data = session['user']
    user = User.query.get(user_data['id'])
    
    # If user not found in database, clear session and redirect to login
    if not user:
        session.pop('user', None)
        flash('Session expired. Please log in again.', 'warning')
        return redirect(url_for('login'))
        
    return render_template('dashboard.html', user=user)

@app.route('/game')
def game():
    """Snake game page"""
    if 'user' not in session:
        flash('Please log in to play the game', 'warning')
        return redirect(url_for('login'))
    
    return render_template('game.html', user=session['user'])

@app.route('/api/save_score', methods=['POST'])
def save_score():
    """API endpoint to save game score"""
    if 'user' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    score = data.get('score', 0)
    time_played = data.get('time_played', 0)
    
    user = User.query.get(session['user']['id'])
    user.games_played += 1
    user.total_time_played += time_played
    
    if score > user.high_score:
        user.high_score = score
        flash(f'New high score: {score}!', 'success')
    
    db.session.commit()
    
    # Update session data
    session['user'] = user.to_dict()
    
    return jsonify({
        'success': True,
        'high_score': user.high_score,
        'games_played': user.games_played
    })

@app.route('/leaderboard')
def leaderboard():
    """Global leaderboard"""
    top_players = User.query.order_by(User.high_score.desc()).limit(10).all()
    return render_template('leaderboard.html', players=top_players)

@app.route('/profile')
def profile():
    """User profile page"""
    if 'user' not in session:
        flash('Please log in to view your profile', 'warning')
        return redirect(url_for('login'))
    
    user = User.query.get(session['user']['id'])
    
    # If user not found in database, clear session and redirect to login
    if not user:
        session.pop('user', None)
        flash('Session expired. Please log in again.', 'warning')
        return redirect(url_for('login'))
        
    return render_template('profile.html', user=user)

@app.route('/logout')
def logout():
    """Logout user"""
    session.pop('user', None)
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('index'))

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
