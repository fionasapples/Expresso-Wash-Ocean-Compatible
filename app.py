"""
Discord Wash Bot Web Application

A web interface for the Discord client tracking bot that allows employees to:
- View available clients (Universal/Available list)
- Claim clients for themselves
- Mark clients as complete
- Reassign clients between employees
- Create new wash lists
- Launch Splashtop remote sessions

This web app shares the same SQLite database with the Discord bot for real-time sync.
"""

from flask import Flask, render_template, session, redirect, url_for, request, jsonify
import os
import sys
import logging
from datetime import datetime

# Import web app specific configuration
try:
    from webapp_config import DATABASE_PATH, SECRET_KEY, DEBUG, ADMIN_USERNAME
except ImportError:
    # Fallback configuration - dynamic database path
    from pathlib import Path
    project_root = Path(__file__).parent.absolute()
    DATABASE_PATH = str(project_root / "client_tracking.db")
    SECRET_KEY = 'discord-wash-bot-v2.6b-secure-key-2025'
    DEBUG = True
    ADMIN_USERNAME = 'whenthepawn24'
from models.database import WebAppDatabase
from models.user import UserManager

# Import route blueprints
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.splashtop import splashtop_bp
from routes.splashtop_prompts import splashtop_prompts_bp
from routes.wash_lists import wash_lists_bp
# Legacy database_api replaced with specialized modules
from routes.credit_card_api import credit_card_api_bp
from routes.photo_upload_api import photo_upload_api_bp
from routes.system_settings_api import system_settings_api_bp
from routes.reminder_tasks_api import reminder_tasks_api_bp
from routes.time_tracking_api import time_tracking_api_bp
from routes.client_management_api import client_management_bp
# Credit card functionality removed - clean slate for future implementation


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = SECRET_KEY
    app.config['DATABASE_PATH'] = DATABASE_PATH
    app.config['DEBUG'] = DEBUG
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize database
    app.db = WebAppDatabase()
    app.user_manager = UserManager(app.db)
    
    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(splashtop_bp, url_prefix='/api/splashtop')
    app.register_blueprint(wash_lists_bp, url_prefix='/api/wash-lists')
    
    # Register clients blueprint for client claiming and management
    from routes.clients import clients_bp
    app.register_blueprint(clients_bp, url_prefix='/api/clients')
    # Register new specialized API modules
    app.register_blueprint(credit_card_api_bp)  # Credit card management API
    app.register_blueprint(photo_upload_api_bp)  # Photo proof upload API
    app.register_blueprint(system_settings_api_bp)  # System settings API
    app.register_blueprint(reminder_tasks_api_bp)  # Reminder tasks API
    app.register_blueprint(time_tracking_api_bp)
    app.register_blueprint(client_management_bp, url_prefix='/api/clients')  # Client management API with comprehensive error handling
    # Credit card blueprint removed - clean slate for future implementation

    
    # Register Splashtop prompts blueprint
    app.register_blueprint(splashtop_prompts_bp, url_prefix='/api/splashtop/prompt')
    
    # ============================================================================
    # EXPERT-LEVEL ERROR HANDLERS - FIX FOR JSON VS HTML ERROR ISSUE
    # ============================================================================
    
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 errors with JSON for API routes, HTML for web routes."""
        if request.path.startswith('/api/'):
            return jsonify({
                'success': False,
                'error': 'Not Found',
                'message': f'API endpoint {request.path} not found',
                'status_code': 404
            }), 404
        try:
            return render_template('errors/404.html'), 404
        except Exception:
            # Fallback if template rendering fails
            return '<h1>Page Not Found</h1><p>The requested page could not be found.</p>', 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 errors with JSON for API routes, HTML for web routes."""
        if request.path.startswith('/api/'):
            return jsonify({
                'success': False,
                'error': 'Internal Server Error',
                'message': 'An internal server error occurred',
                'status_code': 500
            }), 500
        try:
            return render_template('errors/500.html'), 500
        except Exception:
            # Fallback if template rendering fails
            return '<h1>Internal Server Error</h1><p>An error occurred and the error template could not be rendered.</p>', 500
    
    @app.errorhandler(403)
    def forbidden_error(error):
        """Handle 403 errors with JSON for API routes, HTML for web routes."""
        if request.path.startswith('/api/'):
            return jsonify({
                'success': False,
                'error': 'Forbidden',
                'message': 'Access denied',
                'status_code': 403
            }), 403
        return render_template('errors/403.html'), 403
    
    @app.errorhandler(400)
    def bad_request_error(error):
        """Handle 400 errors with JSON for API routes, HTML for web routes."""
        if request.path.startswith('/api/'):
            return jsonify({
                'success': False,
                'error': 'Bad Request',
                'message': 'Invalid request data',
                'status_code': 400
            }), 400
        return render_template('errors/400.html'), 400
    
    # Global exception handler for unhandled exceptions
    @app.errorhandler(Exception)
    def handle_exception(e):
        """Handle all unhandled exceptions with proper JSON/HTML response."""
        # Log the exception
        app.logger.error(f'Unhandled exception: {e}', exc_info=True)
        
        if request.path.startswith('/api/'):
            return jsonify({
                'success': False,
                'error': 'Internal Server Error',
                'message': 'An unexpected error occurred',
                'status_code': 500
            }), 500
        return render_template('errors/500.html'), 500
    
    # Add request logging for debugging
    @app.before_request
    def log_request():
        print(f"📥 REQUEST: {request.method} {request.path} from {request.remote_addr}")
    
    # File serving route for uploaded payment proofs
    @app.route('/uploads/payment_proofs/<filename>')
    def serve_payment_proof(filename):
        """Serve uploaded payment proof images for admin viewing."""
        from flask import send_from_directory
        import os
        
        # Check if user is admin
        username = session.get('username', '')
        if username != 'whenthepawn24':
            return jsonify({
                'success': False,
                'message': 'Admin access required to view payment proofs'
            }), 403
        
        # Serve the file from static/uploads/payment_proofs directory (where files are actually saved)
        uploads_dir = os.path.join(app.root_path, 'static', 'uploads', 'payment_proofs')
        
        try:
            return send_from_directory(uploads_dir, filename)
        except FileNotFoundError:
            return jsonify({
                'success': False,
                'message': 'Payment proof file not found'
            }), 404
    
    # Root route - redirect to login if not authenticated, dashboard if authenticated
    @app.route('/')
    def index():
        print("🏠 ROOT ROUTE ACCESSED")
        if 'username' in session:
            return redirect(url_for('dashboard.index'))
        return redirect(url_for('auth.login'))
    
    # Global template variables
    @app.context_processor
    def inject_globals():
        return {
            'current_user': session.get('username'),
            'is_authenticated': 'username' in session,
            'current_time': datetime.now()
        }
    
    # Note: Error handlers already defined above with JSON/HTML detection
    
    return app

# Create the app instance
app = create_app()

if __name__ == '__main__':
    # Initialize database on startup
    import asyncio
    
    async def init_database():
        await app.db.setup()  # Main bot tables
        await app.db.setup_web_tables()  # Web app specific tables
        print("✅ Database initialized successfully")
    
    try:
        asyncio.run(init_database())
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        print("Continuing anyway...")
    
    print("🚀 Discord Wash Bot Web App Starting...")
    print(f"📊 Database: {DATABASE_PATH}")
    print(f"🌐 Access URL: http://localhost:8080")
    print(f"👥 Multi-user ready for Discord server members")
    print(f"🔑 Login with any Discord username to test")
    
    app.run(host='0.0.0.0', port=8080, debug=True)
