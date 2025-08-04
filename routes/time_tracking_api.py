"""
Time Tracking API Routes

API endpoints for time tracking functionality, integrating with the Time Toad Discord bot
through the shared database.
"""

from flask import Blueprint, request, jsonify, session, current_app
from functools import wraps
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# Create blueprint
time_tracking_api_bp = Blueprint('time_tracking_api', __name__, url_prefix='/api/time')

# Set up logging
logger = logging.getLogger(__name__)

def login_required(f):
    """Decorator to require login for API endpoints."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # For now, allow access to time tracking endpoints
        # TODO: Implement proper authentication later
        return f(*args, **kwargs)
    return decorated_function

def format_duration(seconds: int) -> str:
    """Format seconds into a human-readable duration."""
    if seconds < 60:
        return f"{seconds}s"
    elif seconds < 3600:
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds}s"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining_seconds = seconds % 60
        return f"{hours}h {minutes}m {remaining_seconds}s"

@time_tracking_api_bp.route('/employees', methods=['GET'])
@login_required
def get_all_employees():
    """Get all employees with their current time tracking status."""
    try:
        employees = current_app.db.sync_get_all_employees()
        
        formatted_employees = []
        for emp in employees:
            # Calculate current shift duration if clocked in
            current_shift_duration = 0
            if emp['is_clocked_in'] and emp['current_clock_in_time']:
                clock_in_time = datetime.fromisoformat(emp['current_clock_in_time'])
                current_shift_duration = int((datetime.now() - clock_in_time).total_seconds())
            
            formatted_employees.append({
                'id': emp['id'],
                'name': emp['name'],
                'discord_username': emp['discord_username'],
                'is_clocked_in': bool(emp['is_clocked_in']),
                'current_clock_in_time': emp['current_clock_in_time'],
                'current_shift_duration': current_shift_duration,
                'current_shift_formatted': format_duration(current_shift_duration),
                'total_time_seconds': emp['total_time_seconds'],
                'total_time_formatted': format_duration(emp['total_time_seconds']),
                'pay_period_time_seconds': emp['pay_period_time_seconds'],
                'pay_period_time_formatted': format_duration(emp['pay_period_time_seconds']),
                'pay_period_hours': round(emp['pay_period_time_seconds'] / 3600, 2),
                'last_shift_seconds': emp['last_shift_seconds'],
                'last_shift_formatted': format_duration(emp['last_shift_seconds']),
                'created_at': emp['created_at'],
                'updated_at': emp['updated_at']
            })
        
        logger.info(f"Retrieved {len(formatted_employees)} employees for time tracking")
        
        return jsonify({
            'success': True,
            'employees': formatted_employees
        })
        
    except Exception as e:
        logger.error(f"Error retrieving employees: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve employee data'
        }), 500

@time_tracking_api_bp.route('/test-employees', methods=['GET'])
def test_get_all_employees():
    """Test endpoint to get all employees without authentication."""
    try:
        employees = current_app.db.sync_get_all_employees()
        
        formatted_employees = []
        for emp in employees:
            # Calculate current shift duration if clocked in
            current_shift_duration = 0
            if emp['is_clocked_in'] and emp['current_clock_in_time']:
                clock_in_time = datetime.fromisoformat(emp['current_clock_in_time'])
                current_shift_duration = int((datetime.now() - clock_in_time).total_seconds())
            
            formatted_employees.append({
                'id': emp['id'],
                'name': emp['name'],
                'discord_username': emp['discord_username'],
                'is_clocked_in': bool(emp['is_clocked_in']),
                'current_clock_in_time': emp['current_clock_in_time'],
                'current_shift_duration': current_shift_duration,
                'current_shift_formatted': format_duration(current_shift_duration),
                'total_time_seconds': emp['total_time_seconds'],
                'total_time_formatted': format_duration(emp['total_time_seconds']),
                'pay_period_time_seconds': emp['pay_period_time_seconds'],
                'pay_period_time_formatted': format_duration(emp['pay_period_time_seconds']),
                'pay_period_hours': round(emp['pay_period_time_seconds'] / 3600, 2),
                'last_shift_seconds': emp['last_shift_seconds'],
                'last_shift_formatted': format_duration(emp['last_shift_seconds']),
                'created_at': emp['created_at'],
                'updated_at': emp['updated_at']
            })
        
        logger.info(f"Retrieved {len(formatted_employees)} employees for time tracking")
        
        return jsonify({
            'success': True,
            'employees': formatted_employees
        })
        
    except Exception as e:
        logger.error(f"Error retrieving employees: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve employee data'
        }), 500

@time_tracking_api_bp.route('/employee/<employee_name>', methods=['GET'])
@login_required
def get_employee(employee_name):
    """Get specific employee's time tracking data."""
    try:
        employee = current_app.db.sync_get_employee_by_name(employee_name)
        
        if not employee:
            return jsonify({
                'success': False,
                'message': f'Employee {employee_name} not found'
            }), 404
        
        # Calculate current shift duration if clocked in
        current_shift_duration = 0
        if employee['is_clocked_in'] and employee['current_clock_in_time']:
            clock_in_time = datetime.fromisoformat(employee['current_clock_in_time'])
            current_shift_duration = int((datetime.now() - clock_in_time).total_seconds())
        
        formatted_employee = {
            'id': employee['id'],
            'name': employee['name'],
            'discord_username': employee['discord_username'],
            'is_clocked_in': bool(employee['is_clocked_in']),
            'current_clock_in_time': employee['current_clock_in_time'],
            'current_shift_duration': current_shift_duration,
            'current_shift_formatted': format_duration(current_shift_duration),
            'total_time_seconds': employee['total_time_seconds'],
            'total_time_formatted': format_duration(employee['total_time_seconds']),
            'pay_period_time_seconds': employee['pay_period_time_seconds'],
            'pay_period_time_formatted': format_duration(employee['pay_period_time_seconds']),
            'pay_period_hours': round(employee['pay_period_time_seconds'] / 3600, 2),
            'last_shift_seconds': employee['last_shift_seconds'],
            'last_shift_formatted': format_duration(employee['last_shift_seconds']),
            'created_at': employee['created_at'],
            'updated_at': employee['updated_at']
        }
        
        return jsonify({
            'success': True,
            'employee': formatted_employee
        })
        
    except Exception as e:
        logger.error(f"Error retrieving employee {employee_name}: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve employee data'
        }), 500

@time_tracking_api_bp.route('/clock-in', methods=['POST'])
@login_required
def clock_in():
    """Clock in an employee via web interface."""
    try:
        data = request.get_json()
        
        if not data or not data.get('employee_name'):
            return jsonify({
                'success': False,
                'message': 'Employee name is required'
            }), 400
        
        employee_name = data['employee_name'].strip()
        clock_in_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Check if employee exists and is not already clocked in
        employee = current_app.db.sync_get_employee_by_name(employee_name)
        if employee and employee['is_clocked_in']:
            return jsonify({
                'success': False,
                'message': f'{employee_name} is already clocked in'
            }), 400
        
        # Clock in the employee
        success = current_app.db.sync_clock_in_employee(employee_name, clock_in_time, 'web')
        
        if success:
            logger.info(f"Employee {employee_name} clocked in via web interface")
            return jsonify({
                'success': True,
                'message': f'{employee_name} has been clocked in',
                'clock_in_time': clock_in_time
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Failed to clock in employee'
            }), 500
        
    except Exception as e:
        logger.error(f"Error clocking in employee: {e}")
        return jsonify({
            'success': False,
            'message': 'An error occurred while clocking in'
        }), 500

@time_tracking_api_bp.route('/clock-out', methods=['POST'])
@login_required
def clock_out():
    """Clock out an employee via web interface."""
    try:
        logger.info("Clock-out API endpoint called")
        data = request.get_json()
        logger.info(f"Received data: {data}")
        
        if not data or not data.get('employee_name'):
            logger.error("No employee name provided in request")
            return jsonify({
                'success': False,
                'message': 'Employee name is required'
            }), 400
        
        employee_name = data['employee_name'].strip()
        clock_out_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        logger.info(f"Attempting to clock out employee: {employee_name} at {clock_out_time}")
        
        # Check if employee exists and is clocked in
        logger.info(f"Checking if employee {employee_name} exists and is clocked in...")
        employee = current_app.db.sync_get_employee_by_name(employee_name)
        
        if not employee:
            logger.error(f"Employee {employee_name} not found in database")
            return jsonify({
                'success': False,
                'message': f'Employee {employee_name} not found'
            }), 400
        
        logger.info(f"Employee found: {employee['name']}, is_clocked_in: {employee['is_clocked_in']}")
        
        if not employee['is_clocked_in']:
            logger.error(f"Employee {employee_name} is not clocked in")
            return jsonify({
                'success': False,
                'message': f'{employee_name} is not clocked in'
            }), 400
        
        # Clock out the employee
        logger.info(f"Calling sync_clock_out_employee for {employee_name}...")
        try:
            result = current_app.db.sync_clock_out_employee(employee_name, clock_out_time)
            logger.info(f"Clock-out result: {result}")
        except Exception as db_error:
            logger.error(f"Database error during clock-out: {db_error}")
            return jsonify({
                'success': False,
                'message': f'Database error: {str(db_error)}'
            }), 500
        
        if result:
            logger.info(f"Employee {employee_name} successfully clocked out via web interface")
            return jsonify({
                'success': True,
                'message': f'{employee_name} has been clocked out',
                'clock_out_time': clock_out_time,
                'shift_duration': result['seconds_worked'],
                'shift_duration_formatted': format_duration(result['seconds_worked']),
                'pay_period_total': result['pay_period_time_seconds'],
                'pay_period_total_formatted': format_duration(result['pay_period_time_seconds'])
            })
        else:
            logger.error(f"Clock-out returned None/False for employee {employee_name}")
            return jsonify({
                'success': False,
                'message': 'Failed to clock out employee - database operation returned no result'
            }), 500
        
    except Exception as e:
        logger.error(f"Unexpected error clocking out employee: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'message': f'An error occurred while clocking out: {str(e)}'
        }), 500

@time_tracking_api_bp.route('/stats', methods=['GET'])
@login_required
def get_time_tracking_stats():
    """Get overall time tracking statistics."""
    try:
        employees = current_app.db.sync_get_all_employees()
        
        total_employees = len(employees)
        clocked_in_count = sum(1 for emp in employees if emp['is_clocked_in'])
        total_pay_period_hours = sum(emp['pay_period_time_seconds'] for emp in employees) / 3600
        total_all_time_hours = sum(emp['total_time_seconds'] for emp in employees) / 3600
        
        # Get recent activity (employees who have worked today)
        today = datetime.now().date()
        active_today = []
        
        for emp in employees:
            if emp['last_shift_seconds'] > 0 or emp['is_clocked_in']:
                active_today.append(emp['name'])
        
        stats = {
            'total_employees': total_employees,
            'currently_clocked_in': clocked_in_count,
            'currently_clocked_out': total_employees - clocked_in_count,
            'total_pay_period_hours': round(total_pay_period_hours, 2),
            'total_all_time_hours': round(total_all_time_hours, 2),
            'active_today_count': len(active_today),
            'active_today_names': active_today
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        logger.error(f"Error getting time tracking stats: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve statistics'
        }), 500

def sync_get_all_employees(db):
    """Helper function to get all employees synchronously."""
    try:
        import sqlite3
        with sqlite3.connect(db.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM employees ORDER BY name ASC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
    except Exception as e:
        logger.error(f"Error getting all employees: {e}")
        return []

# Add the helper method to the database class
def add_sync_methods():
    """Add synchronous methods to the database class."""
    from models.database import WebAppDatabase
    
    if not hasattr(WebAppDatabase, 'sync_get_all_employees'):
        WebAppDatabase.sync_get_all_employees = lambda self: sync_get_all_employees(self)

# Call this when the blueprint is registered
add_sync_methods()
