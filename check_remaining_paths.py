#!/usr/bin/env python3
"""
Check Remaining Hardcoded Paths
===============================

Check what the remaining 8 "C:" occurrences are to verify they're not critical.
"""

import os
import re
from pathlib import Path

def check_remaining_c_paths(directory):
    """Check remaining C: path occurrences."""
    
    # Pattern to match C: paths specifically
    c_path_pattern = re.compile(r'["\']([C]:[^"\']*)["\']', re.IGNORECASE)
    
    results = []
    
    # Walk through all Python files
    for root, dirs, files in os.walk(directory):
        # Skip common directories that don't need checking
        dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache', 'node_modules', 'backup_*']]
        
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                relative_path = os.path.relpath(file_path, directory)
                
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = f.readlines()
                    
                    for line_num, line in enumerate(lines, 1):
                        line = line.strip()
                        
                        # Skip comments and empty lines
                        if not line or line.startswith('#'):
                            continue
                            
                        # Check for C: paths
                        matches = c_path_pattern.findall(line)
                        for match in matches:
                            results.append({
                                'file': relative_path,
                                'line': line_num,
                                'path': match,
                                'full_line': line,
                                'context': 'CRITICAL' if is_critical_path(match, line) else 'SAFE'
                            })
                
                except Exception as e:
                    print(f"Error reading {relative_path}: {e}")
    
    return results

def is_critical_path(path, line):
    """Determine if a C: path is critical (needs fixing) or safe (can be ignored)."""
    
    # Critical patterns that need fixing
    critical_patterns = [
        'sys.path',
        'UPLOAD_FOLDER',
        'DATABASE_PATH',
        'db_path',
        'client_tracking.db',
        'discord-wash-bot',
        'CascadeProjects'
    ]
    
    # Safe patterns that can be ignored
    safe_patterns = [
        'example',
        'comment',
        'docstring',
        'print',
        'log',
        'test',
        'backup'
    ]
    
    path_lower = path.lower()
    line_lower = line.lower()
    
    # Check if it's a critical path
    for pattern in critical_patterns:
        if pattern.lower() in path_lower or pattern.lower() in line_lower:
            return True
    
    # Check if it's a safe path
    for pattern in safe_patterns:
        if pattern.lower() in line_lower:
            return False
    
    # Default to critical for unknown paths
    return True

def main():
    """Main function to check remaining C: paths."""
    directory = os.path.dirname(os.path.abspath(__file__))
    
    print("🔍 CHECKING REMAINING C: PATHS")
    print("=" * 50)
    print(f"Scanning directory: {directory}")
    print()
    
    results = check_remaining_c_paths(directory)
    
    if not results:
        print("🎉 NO C: PATHS FOUND! All hardcoded paths successfully converted!")
        return
    
    print(f"📋 Found {len(results)} remaining C: path occurrences:")
    print()
    
    # Separate critical from safe
    critical_paths = [r for r in results if r['context'] == 'CRITICAL']
    safe_paths = [r for r in results if r['context'] == 'SAFE']
    
    if critical_paths:
        print("🚨 CRITICAL PATHS (Need Fixing):")
        for result in critical_paths:
            print(f"   📁 {result['file']}")
            print(f"      Line {result['line']:3d}: {result['path']}")
            print(f"      Context: {result['full_line'][:80]}...")
            print()
    
    if safe_paths:
        print("✅ SAFE PATHS (Can be ignored):")
        for result in safe_paths:
            print(f"   📁 {result['file']}")
            print(f"      Line {result['line']:3d}: {result['path']}")
            print(f"      Context: {result['full_line'][:80]}...")
            print()
    
    # Summary
    print("📊 SUMMARY:")
    print(f"   🚨 Critical paths needing fixes: {len(critical_paths)}")
    print(f"   ✅ Safe paths (can ignore): {len(safe_paths)}")
    print(f"   📋 Total C: paths found: {len(results)}")
    
    if len(critical_paths) == 0:
        print("\n🎉 SUCCESS! All critical hardcoded paths have been converted to dynamic paths!")
        print("✅ The remaining paths are safe and don't need fixing.")
    else:
        print(f"\n⚠️  {len(critical_paths)} critical path(s) still need to be fixed.")

if __name__ == "__main__":
    main()
