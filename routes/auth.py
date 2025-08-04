"""
Authentication routes for the Discord Wash Bot Web Application.

Handles user login, logout, and session management.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify, current_app
import logging

auth_bp = Blueprint('auth', __name__)
logger = logging.getLogger(__name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login with Discord username."""
    print(f"🌐 LOGIN ROUTE ACCESSED - Method: {request.method}")
    
    if request.method == 'GET':
        # If user is already logged in, redirect to dashboard
        if 'username' in session:
            return redirect(url_for('dashboard.index'))
        
        return render_template('auth/login.html')
    
    elif request.method == 'POST':
        username = request.form.get('username', '').strip()
        
        if not username:
            flash('Please enter your Discord username.', 'error')
            return render_template('auth/login.html')
        
        # Authenticate user
        print(f"🔍 Attempting to authenticate user: {username}")
        user = current_app.user_manager.sync_authenticate_user(username)
        print(f"🔍 Authentication result: {user}")
        
        if user:
            # Create session
            session_token = current_app.user_manager.sync_create_session(user['id'])
            
            if session_token:
                # Store user info in session
                session['username'] = user['discord_username']
                session['display_name'] = user['display_name']
                session['user_id'] = user['id']
                session['session_token'] = session_token
                session.permanent = True
                
                logger.info(f"User {username} logged in successfully")
                flash(f'Welcome, {user["display_name"] or username}!', 'success')
                
                # Redirect to the page they were trying to access, or dashboard
                next_page = request.args.get('next')
                if next_page:
                    return redirect(next_page)
                return redirect(url_for('dashboard.index'))
            else:
                flash('Failed to create session. Please try again.', 'error')
        else:
            flash('Invalid username. Please check your Discord username and try again.', 'error')
        
        return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    """Handle user logout."""
    session_token = session.get('session_token')
    username = session.get('username')
    
    if session_token:
        # Remove session from database
        current_app.user_manager.sync_logout_user(session_token)
    
    # Clear Flask session
    session.clear()
    
    if username:
        logger.info(f"User {username} logged out")
        flash('You have been logged out successfully.', 'info')
    
    return redirect(url_for('auth.login'))

@auth_bp.route('/check-session')
def check_session():
    """API endpoint to check if user session is valid."""
    try:
        # Simple session check - just verify username exists in session
        username = session.get('username')
        
        if username:
            return jsonify({
                'valid': True,
                'username': username,
                'display_name': username  # Use username as display name for simplicity
            })
        else:
            return jsonify({'valid': False, 'message': 'No active session'})
            
    except Exception as e:
        # Log the error but don't crash
        print(f"Session check error: {e}")
        return jsonify({'valid': False, 'message': 'Session check failed'})

def login_required(f):
    """Decorator to require login for routes."""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('auth.login', next=request.url))
        
        # Validate session token
        session_token = session.get('session_token')
        if session_token:
            user = current_app.user_manager.sync_validate_session(session_token)
            if not user:
                # Session expired, clear and redirect to login
                session.clear()
                flash('Your session has expired. Please log in again.', 'warning')
                return redirect(url_for('auth.login', next=request.url))
        
        return f(*args, **kwargs)
    
    return decorated_function

def api_login_required(f):
    """Decorator to require login for API routes - returns JSON responses."""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            if 'username' not in session:
                logger.warning(f"API access denied - no username in session for {request.endpoint}")
                return jsonify({
                    'success': False,
                    'message': 'Authentication required',
                    'error': 'No active session'
                }), 401
            
            # Validate session token
            session_token = session.get('session_token')
            if session_token:
                user = current_app.user_manager.sync_validate_session(session_token)
                if not user:
                    # Session expired, clear session
                    session.clear()
                    logger.warning(f"API access denied - session expired for {request.endpoint}")
                    return jsonify({
                        'success': False,
                        'message': 'Session expired',
                        'error': 'Invalid or expired session token'
                    }), 401
            else:
                logger.warning(f"API access denied - no session token for {request.endpoint}")
                return jsonify({
                    'success': False,
                    'message': 'Authentication required',
                    'error': 'No session token'
                }), 401
            
            return f(*args, **kwargs)
            
        except Exception as e:
            logger.error(f"Authentication error in API endpoint {request.endpoint}: {e}")
            return jsonify({
                'success': False,
                'message': 'Authentication error',
                'error': str(e)
            }), 500
    
    return decorated_function
