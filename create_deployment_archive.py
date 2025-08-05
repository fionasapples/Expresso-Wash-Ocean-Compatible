#!/usr/bin/env python3
"""
Deployment Archive Creator
=========================

Creates a clean deployment archive for DigitalOcean upload.
Excludes development files and includes only production-ready code.
"""

import os
import shutil
import zipfile
from pathlib import Path
from datetime import datetime

class DeploymentArchiveCreator:
    """Creates clean deployment archives."""
    
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.archive_name = f"discord-wash-bot-deployment-{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
        
        # Files and directories to EXCLUDE from deployment
        self.exclude_patterns = {
            # Development and testing files
            '__pycache__',
            '*.pyc',
            '*.pyo',
            '*.pyd',
            '.pytest_cache',
            'test_*.py',
            '*_test.py',
            'verify_deployment_ready.py',
            'create_deployment_archive.py',
            
            # Analysis and utility scripts
            'comprehensive_path_mapper.py',
            'find_hardcoded_paths.py',
            'refactor_dynamic_paths.py',
            'check_remaining_paths.py',
            'hardcoded_paths_report.json',
            
            # Git and version control
            '.git',
            '.gitignore',
            '.gitattributes',
            
            # IDE and editor files
            '.vscode',
            '.idea',
            '*.swp',
            '*.swo',
            '*~',
            
            # OS files
            '.DS_Store',
            'Thumbs.db',
            'desktop.ini',
            
            # Backup files
            '*.bak',
            '*.backup',
            '*_backup*',
            
            # Log files
            '*.log',
            'logs',
            
            # Environment files (will be created on server)
            '.env',
            '.env.local',
            '.env.production',
            
            # Documentation (optional - can include if needed)
            'README.md',
            'CHANGELOG.md',
            'docs',
        }
        
        # Files that MUST be included
        self.required_files = {
            'app.py',
            'webapp_config.py',
            'client_tracking.db',
            'requirements.txt',
            'models',
            'routes',
            'templates',
            'static',
        }
    
    def should_exclude(self, path: Path) -> bool:
        """Check if a path should be excluded from deployment."""
        
        path_str = str(path.relative_to(self.project_root))
        
        for pattern in self.exclude_patterns:
            if pattern.startswith('*') and pattern.endswith('*'):
                # Contains pattern
                if pattern[1:-1] in path_str:
                    return True
            elif pattern.startswith('*'):
                # Ends with pattern
                if path_str.endswith(pattern[1:]):
                    return True
            elif pattern.endswith('*'):
                # Starts with pattern
                if path_str.startswith(pattern[:-1]):
                    return True
            else:
                # Exact match or directory name
                if path.name == pattern or pattern in path_str:
                    return True
        
        return False
    
    def create_archive(self) -> str:
        """Create deployment archive."""
        
        print("🚀 CREATING DEPLOYMENT ARCHIVE")
        print("=" * 50)
        print(f"Project Root: {self.project_root}")
        print(f"Archive Name: {self.archive_name}")
        print()
        
        archive_path = self.project_root / self.archive_name
        included_files = []
        excluded_files = []
        
        with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            
            for root, dirs, files in os.walk(self.project_root):
                root_path = Path(root)
                
                # Skip excluded directories
                dirs[:] = [d for d in dirs if not self.should_exclude(root_path / d)]
                
                for file in files:
                    file_path = root_path / file
                    
                    # Skip the archive itself
                    if file == self.archive_name:
                        continue
                    
                    if self.should_exclude(file_path):
                        excluded_files.append(str(file_path.relative_to(self.project_root)))
                        continue
                    
                    # Add to archive
                    arcname = str(file_path.relative_to(self.project_root))
                    zipf.write(file_path, arcname)
                    included_files.append(arcname)
        
        self.print_summary(included_files, excluded_files, archive_path)
        return str(archive_path)
    
    def print_summary(self, included_files: list, excluded_files: list, archive_path: Path):
        """Print archive creation summary."""
        
        print("📦 ARCHIVE CONTENTS:")
        print(f"   ✅ Included files: {len(included_files)}")
        print(f"   ❌ Excluded files: {len(excluded_files)}")
        print(f"   📁 Archive size: {archive_path.stat().st_size / 1024 / 1024:.2f} MB")
        print()
        
        print("✅ INCLUDED FILES:")
        for file in sorted(included_files)[:20]:  # Show first 20
            print(f"   + {file}")
        if len(included_files) > 20:
            print(f"   ... and {len(included_files) - 20} more files")
        print()
        
        print("❌ EXCLUDED FILES:")
        for file in sorted(excluded_files)[:10]:  # Show first 10
            print(f"   - {file}")
        if len(excluded_files) > 10:
            print(f"   ... and {len(excluded_files) - 10} more files")
        print()
        
        # Verify required files are included
        missing_required = []
        for required in self.required_files:
            if not any(required in f for f in included_files):
                missing_required.append(required)
        
        if missing_required:
            print("⚠️  MISSING REQUIRED FILES:")
            for missing in missing_required:
                print(f"   ! {missing}")
            print()
        else:
            print("✅ ALL REQUIRED FILES INCLUDED")
            print()
        
        print("🎯 DEPLOYMENT ARCHIVE READY:")
        print(f"   📦 {archive_path}")
        print()
        print("🚀 NEXT STEPS:")
        print("1. Upload archive to DigitalOcean server")
        print("2. Extract and configure on Linux")
        print("3. Install dependencies and test")
        print("4. Configure systemd service")
        print("5. Verify production deployment")

def main():
    """Create deployment archive."""
    
    creator = DeploymentArchiveCreator()
    archive_path = creator.create_archive()
    
    print(f"\n✅ Archive created successfully: {archive_path}")

if __name__ == "__main__":
    main()
