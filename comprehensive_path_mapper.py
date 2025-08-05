#!/usr/bin/env python3
"""
Comprehensive Hardcoded Path Mapper and Fixer
==============================================

Create a complete map of ALL hardcoded paths and their exact locations,
then systematically fix every single one.
"""

import os
import re
from pathlib import Path
import shutil
from datetime import datetime
import json

class PathMapper:
    """Comprehensive path mapping and fixing utility."""
    
    def __init__(self, directory):
        self.directory = Path(directory)
        self.hardcoded_paths = []
        self.fixes_applied = []
        
    def scan_all_hardcoded_paths(self):
        """Scan for ALL types of hardcoded paths comprehensively."""
        
        print("🔍 COMPREHENSIVE HARDCODED PATH SCAN")
        print("=" * 60)
        
        # Patterns to detect different types of hardcoded paths
        path_patterns = {
            'windows_absolute': r'["\']([C-Z]:\\[^"\']*)["\']',
            'unix_absolute': r'["\'](/[^"\']*)["\']',
            'database_path_var': r'(DATABASE_PATH|db_path)\s*=\s*r?["\']([^"\']*)["\']',
            'upload_folder_var': r'UPLOAD_FOLDER\s*=\s*r?["\']([^"\']*)["\']',
            'sys_path_insert': r'sys\.path\.insert\([^)]*["\']([^"\']*)["\'][^)]*\)',
            'project_references': r'["\']([^"\']*(?:discord-wash-bot|client-tracking-bot|CascadeProjects)[^"\']*)["\']',
        }
        
        for root, dirs, files in os.walk(self.directory):
            # Skip backup and cache directories
            dirs[:] = [d for d in dirs if not d.startswith(('backup_', '.git', '__pycache__', '.pytest_cache'))]
            
            for file in files:
                if file.endswith('.py'):
                    file_path = Path(root) / file
                    relative_path = file_path.relative_to(self.directory)
                    
                    self._scan_file_for_paths(file_path, relative_path, path_patterns)
        
        # Sort by file for better organization
        self.hardcoded_paths.sort(key=lambda x: (x['file'], x['line']))
        
        return self.hardcoded_paths
    
    def _scan_file_for_paths(self, file_path, relative_path, patterns):
        """Scan a single file for hardcoded paths."""
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                line_stripped = line.strip()
                
                # Skip comments and empty lines
                if not line_stripped or line_stripped.startswith('#'):
                    continue
                
                # Check each pattern type
                for pattern_name, pattern in patterns.items():
                    matches = re.finditer(pattern, line, re.IGNORECASE)
                    
                    for match in matches:
                        path_found = match.group(1) if pattern_name != 'database_path_var' else match.group(2)
                        
                        # Filter out false positives
                        if self._is_real_hardcoded_path(path_found, line_stripped, pattern_name):
                            self.hardcoded_paths.append({
                                'file': str(relative_path),
                                'line': line_num,
                                'pattern_type': pattern_name,
                                'path': path_found,
                                'full_line': line_stripped,
                                'variable_name': match.group(1) if pattern_name == 'database_path_var' else None,
                                'priority': self._get_fix_priority(pattern_name, path_found),
                                'fix_strategy': self._get_fix_strategy(pattern_name, relative_path)
                            })
                            
        except Exception as e:
            print(f"⚠️  Error scanning {relative_path}: {e}")
    
    def _is_real_hardcoded_path(self, path, line, pattern_type):
        """Determine if this is a real hardcoded path that needs fixing."""
        
        # Skip obvious false positives
        false_positives = [
            'utf-8', 'iso-8859-1', 'ascii',
            'SELECT', 'INSERT', 'UPDATE', 'DELETE',
            'http://', 'https://',
            'localhost', '127.0.0.1'
        ]
        
        path_lower = path.lower()
        line_lower = line.lower()
        
        # Check false positives
        for fp in false_positives:
            if fp in path_lower or fp in line_lower:
                return False
        
        # Pattern-specific checks
        if pattern_type == 'windows_absolute':
            return path.startswith(('C:', 'D:', 'E:', 'F:')) and len(path) > 3
        elif pattern_type == 'database_path_var':
            return 'client_tracking.db' in path or 'discord-wash-bot' in path
        elif pattern_type == 'upload_folder_var':
            return 'uploads' in path or 'static' in path
        elif pattern_type == 'sys_path_insert':
            return 'CascadeProjects' in path or 'client-tracking-bot' in path
        elif pattern_type == 'project_references':
            return any(ref in path for ref in ['discord-wash-bot', 'client-tracking-bot', 'CascadeProjects'])
        
        return True
    
    def _get_fix_priority(self, pattern_type, path):
        """Get priority level for fixing (1=critical, 2=important, 3=nice-to-have)."""
        
        priority_map = {
            'database_path_var': 1,  # Critical - breaks functionality
            'upload_folder_var': 1,  # Critical - breaks file uploads
            'sys_path_insert': 1,    # Critical - breaks imports
            'windows_absolute': 2,   # Important - platform specific
            'project_references': 2, # Important - deployment issues
            'unix_absolute': 3       # Nice-to-have - usually not critical
        }
        
        return priority_map.get(pattern_type, 2)
    
    def _get_fix_strategy(self, pattern_type, file_path):
        """Determine the appropriate fix strategy for this path type."""
        
        if pattern_type == 'database_path_var':
            if 'routes' in str(file_path):
                return 'dynamic_db_path_routes'
            elif 'models' in str(file_path):
                return 'dynamic_db_path_models'
            else:
                return 'dynamic_db_path_root'
        elif pattern_type == 'upload_folder_var':
            return 'dynamic_upload_folder'
        elif pattern_type == 'sys_path_insert':
            return 'dynamic_sys_path'
        elif pattern_type in ['windows_absolute', 'project_references']:
            return 'pathlib_conversion'
        
        return 'manual_review'
    
    def generate_comprehensive_report(self):
        """Generate a detailed report of all hardcoded paths found."""
        
        print(f"\n📊 COMPREHENSIVE HARDCODED PATH REPORT")
        print("=" * 60)
        print(f"Total hardcoded paths found: {len(self.hardcoded_paths)}")
        
        # Group by priority
        by_priority = {}
        for path_info in self.hardcoded_paths:
            priority = path_info['priority']
            if priority not in by_priority:
                by_priority[priority] = []
            by_priority[priority].append(path_info)
        
        priority_names = {1: "🚨 CRITICAL", 2: "⚠️  IMPORTANT", 3: "ℹ️  NICE-TO-HAVE"}
        
        for priority in sorted(by_priority.keys()):
            paths = by_priority[priority]
            print(f"\n{priority_names[priority]} ({len(paths)} paths):")
            
            # Group by file for better readability
            by_file = {}
            for path_info in paths:
                file_name = path_info['file']
                if file_name not in by_file:
                    by_file[file_name] = []
                by_file[file_name].append(path_info)
            
            for file_name, file_paths in sorted(by_file.items()):
                print(f"\n   📁 {file_name}")
                for path_info in file_paths:
                    print(f"      Line {path_info['line']:3d}: {path_info['pattern_type']}")
                    print(f"               Path: {path_info['path']}")
                    print(f"               Strategy: {path_info['fix_strategy']}")
                    print(f"               Context: {path_info['full_line'][:60]}...")
        
        # Summary by pattern type
        print(f"\n📈 BREAKDOWN BY PATTERN TYPE:")
        by_pattern = {}
        for path_info in self.hardcoded_paths:
            pattern = path_info['pattern_type']
            by_pattern[pattern] = by_pattern.get(pattern, 0) + 1
        
        for pattern, count in sorted(by_pattern.items(), key=lambda x: x[1], reverse=True):
            print(f"   {pattern}: {count} occurrences")
        
        return by_priority
    
    def create_fix_plan(self):
        """Create a systematic fix plan for all hardcoded paths."""
        
        print(f"\n🔧 SYSTEMATIC FIX PLAN")
        print("=" * 40)
        
        # Group by fix strategy
        by_strategy = {}
        for path_info in self.hardcoded_paths:
            strategy = path_info['fix_strategy']
            if strategy not in by_strategy:
                by_strategy[strategy] = []
            by_strategy[strategy].append(path_info)
        
        fix_templates = {
            'dynamic_db_path_routes': '''# Dynamic database path for routes
from pathlib import Path
project_root = Path(__file__).parent.parent.absolute()
DATABASE_PATH = str(project_root / "client_tracking.db")''',
            
            'dynamic_db_path_models': '''# Dynamic database path for models  
from pathlib import Path
project_root = Path(__file__).parent.parent.absolute()
db_path = str(project_root / "client_tracking.db")''',
            
            'dynamic_db_path_root': '''# Dynamic database path for root files
from pathlib import Path
project_root = Path(__file__).parent.absolute()
DATABASE_PATH = str(project_root / "client_tracking.db")''',
            
            'dynamic_upload_folder': '''# Dynamic upload folder path
from pathlib import Path
project_root = Path(__file__).parent.parent.absolute()
UPLOAD_FOLDER = project_root / "static" / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
UPLOAD_FOLDER = str(UPLOAD_FOLDER)''',
            
            'dynamic_sys_path': '''# Dynamic sys.path addition
import sys
from pathlib import Path
project_root = Path(__file__).parent.parent.absolute()
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))'''
        }
        
        for strategy, paths in by_strategy.items():
            print(f"\n🎯 {strategy.upper()} ({len(paths)} files):")
            
            if strategy in fix_templates:
                print(f"   Template:")
                for line in fix_templates[strategy].split('\n'):
                    print(f"      {line}")
            
            print(f"   Files to fix:")
            files_to_fix = set(path_info['file'] for path_info in paths)
            for file_name in sorted(files_to_fix):
                lines = [p['line'] for p in paths if p['file'] == file_name]
                print(f"      📄 {file_name} (lines: {', '.join(map(str, lines))})")
        
        return by_strategy, fix_templates
    
    def save_detailed_report(self, filename="hardcoded_paths_report.json"):
        """Save detailed report to JSON file for reference."""
        
        report_data = {
            'scan_timestamp': datetime.now().isoformat(),
            'total_paths_found': len(self.hardcoded_paths),
            'paths': self.hardcoded_paths,
            'summary_by_priority': {},
            'summary_by_pattern': {},
            'summary_by_file': {}
        }
        
        # Add summaries
        for path_info in self.hardcoded_paths:
            # By priority
            priority = path_info['priority']
            report_data['summary_by_priority'][priority] = report_data['summary_by_priority'].get(priority, 0) + 1
            
            # By pattern
            pattern = path_info['pattern_type']
            report_data['summary_by_pattern'][pattern] = report_data['summary_by_pattern'].get(pattern, 0) + 1
            
            # By file
            file_name = path_info['file']
            report_data['summary_by_file'][file_name] = report_data['summary_by_file'].get(file_name, 0) + 1
        
        report_path = self.directory / filename
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"📄 Detailed report saved to: {report_path}")
        return report_path

def main():
    """Main function to run comprehensive path mapping."""
    
    directory = Path(__file__).parent.absolute()
    mapper = PathMapper(directory)
    
    print("🚀 COMPREHENSIVE HARDCODED PATH ANALYSIS")
    print("=" * 70)
    print(f"Scanning directory: {directory}")
    
    # Scan for all hardcoded paths
    hardcoded_paths = mapper.scan_all_hardcoded_paths()
    
    if not hardcoded_paths:
        print("\n🎉 NO HARDCODED PATHS FOUND!")
        print("✅ All paths are already dynamic!")
        return
    
    # Generate comprehensive report
    by_priority = mapper.generate_comprehensive_report()
    
    # Create systematic fix plan
    by_strategy, fix_templates = mapper.create_fix_plan()
    
    # Save detailed report
    report_path = mapper.save_detailed_report()
    
    # Final summary
    critical_count = len(by_priority.get(1, []))
    important_count = len(by_priority.get(2, []))
    nice_to_have_count = len(by_priority.get(3, []))
    
    print(f"\n🎯 FINAL SUMMARY:")
    print(f"   🚨 Critical paths: {critical_count}")
    print(f"   ⚠️  Important paths: {important_count}")
    print(f"   ℹ️  Nice-to-have paths: {nice_to_have_count}")
    print(f"   📊 Total paths: {len(hardcoded_paths)}")
    print(f"   📄 Detailed report: {report_path}")
    
    if critical_count > 0:
        print(f"\n🚨 IMMEDIATE ACTION REQUIRED:")
        print(f"   Fix {critical_count} critical paths first!")
        print(f"   These will break functionality if not fixed.")
    else:
        print(f"\n✅ No critical paths found!")

if __name__ == "__main__":
    main()
