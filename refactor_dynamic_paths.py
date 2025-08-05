#!/usr/bin/env python3
"""
Dynamic Path Refactor
====================

Convert hardcoded Windows file system paths to dynamic, cross-platform paths using pathlib.
Only targets actual file system paths, not Flask routes or regex patterns.
"""

import os
import re
from pathlib import Path
import shutil
from datetime import datetime

def create_backup(directory):
    """Create a backup of the directory before making changes."""
    backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_path = Path(directory).parent / backup_name
    
    print(f"📦 Creating backup: {backup_path}")
    shutil.copytree(directory, backup_path)
    return backup_path

def get_project_root():
    """Get the project root directory dynamically."""
    return Path(__file__).parent.absolute()

def refactor_sys_path_inserts(directory):
    """Refactor sys.path.insert statements to use dynamic paths."""
    
    files_to_fix = [
        "models/client_database.py",
        "models/client_database_unified.py", 
        "models/time_database.py",
        "models/web_database.py",
        "routes/credit_card_api.py",
        "routes/photo_upload_api.py",
        "routes/reminder_tasks_api.py",
        "routes/system_settings_api.py"
    ]
    
    fixes_made = 0
    
    # Dynamic path template
    new_sys_path_code = '''import sys
from pathlib import Path

# Add project root to Python path dynamically
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))'''
    
    for file_path in files_to_fix:
        full_path = Path(directory) / file_path
        
        if not full_path.exists():
            print(f"⚠️  File not found: {file_path}")
            continue
            
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Pattern to match the hardcoded sys.path.insert
            pattern = r'sys\.path\.insert\(0,\s*r?"C:\\Users\\logan\\CascadeProjects\\client-tracking-bot"\)'
            
            if re.search(pattern, content):
                # Replace with dynamic path
                content = re.sub(pattern, '', content)
                
                # Add the new dynamic import at the top after existing imports
                import_section_end = content.find('\n\n')
                if import_section_end != -1:
                    content = content[:import_section_end] + '\n\n' + new_sys_path_code + content[import_section_end:]
                else:
                    content = new_sys_path_code + '\n\n' + content
                
                # Write back
                with open(full_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                fixes_made += 1
                print(f"✅ Fixed sys.path in: {file_path}")
            else:
                print(f"ℹ️  No hardcoded sys.path found in: {file_path}")
                
        except Exception as e:
            print(f"❌ Error processing {file_path}: {e}")
    
    return fixes_made

def refactor_upload_folder_path(directory):
    """Refactor the hardcoded upload folder path in photo_upload_api.py."""
    
    file_path = Path(directory) / "routes" / "photo_upload_api.py"
    
    if not file_path.exists():
        print("⚠️  photo_upload_api.py not found")
        return 0
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Pattern to match the hardcoded upload folder
        pattern = r'UPLOAD_FOLDER = r"C:\\Users\\logan\\CascadeProjects\\client-tracking-bot\\discord-wash-bot-unified\\static\\uploads"'
        
        if re.search(pattern, content):
            # Replace with dynamic path
            new_upload_code = '''# Dynamic upload folder path
from pathlib import Path
project_root = Path(__file__).parent.parent.absolute()
UPLOAD_FOLDER = project_root / "static" / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)  # Ensure directory exists
UPLOAD_FOLDER = str(UPLOAD_FOLDER)  # Convert back to string for Flask'''
            
            content = re.sub(pattern, new_upload_code, content)
            
            # Write back
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Fixed upload folder path in photo_upload_api.py")
            return 1
        else:
            print("ℹ️  No hardcoded upload folder found in photo_upload_api.py")
            return 0
            
    except Exception as e:
        print(f"❌ Error processing photo_upload_api.py: {e}")
        return 0

def create_env_template(directory):
    """Create a .env template file for future configuration."""
    
    env_template = """# Discord Wash Bot Configuration
# Copy this file to .env and customize as needed

# Database Configuration
DATABASE_PATH=client_tracking.db

# Upload Configuration  
UPLOAD_FOLDER=static/uploads

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here

# Optional: Custom project paths
# PROJECT_ROOT=auto-detected
# STATIC_FOLDER=static
# TEMPLATES_FOLDER=templates

# Optional: External Service Configuration
# DISCORD_TOKEN=your-discord-token
# SPLASHTOP_API_KEY=your-splashtop-key
"""
    
    env_path = Path(directory) / ".env.template"
    
    try:
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write(env_template)
        
        print("✅ Created .env.template file")
        return True
        
    except Exception as e:
        print(f"❌ Error creating .env.template: {e}")
        return False

def create_path_config_module(directory):
    """Create a centralized path configuration module."""
    
    config_code = '''"""
Path Configuration Module
========================

Centralized, cross-platform path management for the Discord Wash Bot.
"""

import os
from pathlib import Path

class PathConfig:
    """Centralized path configuration for cross-platform compatibility."""
    
    def __init__(self):
        # Auto-detect project root
        self.project_root = Path(__file__).parent.absolute()
        
        # Core directories
        self.static_dir = self.project_root / "static"
        self.templates_dir = self.project_root / "templates"
        self.uploads_dir = self.static_dir / "uploads"
        self.models_dir = self.project_root / "models"
        self.routes_dir = self.project_root / "routes"
        
        # Database path (can be overridden by environment variable)
        self.database_path = self.project_root / os.getenv("DATABASE_PATH", "client_tracking.db")
        
        # Ensure critical directories exist
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.static_dir.mkdir(parents=True, exist_ok=True)
    
    def get_upload_folder(self):
        """Get upload folder path as string (for Flask compatibility)."""
        return str(self.uploads_dir)
    
    def get_database_path(self):
        """Get database path as string."""
        return str(self.database_path)
    
    def get_static_folder(self):
        """Get static folder path as string."""
        return str(self.static_dir)
    
    def get_templates_folder(self):
        """Get templates folder path as string."""
        return str(self.templates_dir)

# Global instance
paths = PathConfig()
'''
    
    config_path = Path(directory) / "path_config.py"
    
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_code)
        
        print("✅ Created path_config.py module")
        return True
        
    except Exception as e:
        print(f"❌ Error creating path_config.py: {e}")
        return False

def test_imports_after_refactor(directory):
    """Test that all modules can still be imported after refactoring."""
    
    print("\n🔍 TESTING IMPORTS AFTER REFACTOR")
    print("=" * 40)
    
    test_modules = [
        "models.client_database",
        "models.client_database_unified", 
        "models.time_database",
        "models.web_database",
        "routes.photo_upload_api",
        "path_config"
    ]
    
    import sys
    original_path = sys.path[:]
    
    try:
        # Add the refactored directory to path
        sys.path.insert(0, str(directory))
        
        success_count = 0
        
        for module_name in test_modules:
            try:
                __import__(module_name)
                print(f"✅ {module_name}")
                success_count += 1
            except Exception as e:
                print(f"❌ {module_name}: {e}")
        
        print(f"\n📊 Import Test Results: {success_count}/{len(test_modules)} successful")
        return success_count == len(test_modules)
        
    finally:
        # Restore original sys.path
        sys.path[:] = original_path

def main():
    """Main refactoring function."""
    
    directory = Path(__file__).parent.absolute()
    
    print("🔧 DYNAMIC PATH REFACTOR")
    print("=" * 50)
    print(f"Working directory: {directory}")
    print()
    
    # Create backup
    backup_path = create_backup(directory)
    print(f"✅ Backup created at: {backup_path}")
    print()
    
    # Refactor sys.path.insert statements
    print("🔄 REFACTORING SYS.PATH STATEMENTS")
    sys_path_fixes = refactor_sys_path_inserts(directory)
    print(f"✅ Fixed {sys_path_fixes} sys.path statements")
    print()
    
    # Refactor upload folder path
    print("🔄 REFACTORING UPLOAD FOLDER PATH")
    upload_fixes = refactor_upload_folder_path(directory)
    print(f"✅ Fixed {upload_fixes} upload folder paths")
    print()
    
    # Create configuration files
    print("🔄 CREATING CONFIGURATION FILES")
    create_env_template(directory)
    create_path_config_module(directory)
    print()
    
    # Test imports
    imports_ok = test_imports_after_refactor(directory)
    
    # Summary
    print("\n🎉 REFACTOR COMPLETE!")
    print("=" * 30)
    print(f"✅ Sys.path fixes: {sys_path_fixes}")
    print(f"✅ Upload path fixes: {upload_fixes}")
    print(f"✅ Config files created: 2")
    print(f"✅ Import tests: {'PASSED' if imports_ok else 'FAILED'}")
    print(f"📦 Backup available at: {backup_path}")
    
    if imports_ok:
        print("\n🚀 Ready for local testing!")
        print("Next steps:")
        print("1. Test Flask application startup")
        print("2. Test database operations")
        print("3. Test file uploads")
        print("4. Verify cross-platform compatibility")
    else:
        print("\n⚠️  Import issues detected - review errors above")
        print(f"Restore from backup if needed: {backup_path}")

if __name__ == "__main__":
    main()
