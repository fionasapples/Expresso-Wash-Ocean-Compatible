#!/usr/bin/env python3
"""
Hardcoded Path Finder
====================

Find all hardcoded paths in the discord-wash-bot-unified folder.
"""

import os
import re
from pathlib import Path

def find_hardcoded_paths(directory):
    """Find all hardcoded paths in Python files."""
    
    # Patterns to match hardcoded paths
    path_patterns = [
        # Windows absolute paths
        r'["\']([A-Z]:\\[^"\']*)["\']',
        # Unix absolute paths  
        r'["\'](/[^"\']*)["\']',
        # Relative paths with backslashes (Windows style)
        r'["\']([^"\']*\\[^"\']*)["\']',
        # Common hardcoded directory patterns
        r'["\']([^"\']*discord-wash-bot[^"\']*)["\']',
        r'["\']([^"\']*client-tracking[^"\']*)["\']',
        r'["\']([^"\']*CascadeProjects[^"\']*)["\']',
        r'["\']([^"\']*Users\\logan[^"\']*)["\']',
    ]
    
    compiled_patterns = [re.compile(pattern, re.IGNORECASE) for pattern in path_patterns]
    
    results = []
    
    # Walk through all Python files
    for root, dirs, files in os.walk(directory):
        # Skip common directories that don't need checking
        dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.pytest_cache', 'node_modules']]
        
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
                            
                        # Check each pattern
                        for pattern in compiled_patterns:
                            matches = pattern.findall(line)
                            for match in matches:
                                # Filter out common false positives
                                if not is_false_positive(match):
                                    results.append({
                                        'file': relative_path,
                                        'line': line_num,
                                        'path': match,
                                        'full_line': line
                                    })
                
                except Exception as e:
                    print(f"Error reading {relative_path}: {e}")
    
    return results

def is_false_positive(path):
    """Filter out common false positives."""
    false_positives = [
        # Common non-path strings
        'utf-8', 'iso-8859-1', 'ascii',
        # SQL patterns
        'SELECT', 'INSERT', 'UPDATE', 'DELETE',
        # Common file extensions only
        '.py', '.txt', '.log', '.db',
        # Single characters or very short strings
    ]
    
    if len(path) < 3:
        return True
        
    for fp in false_positives:
        if fp.lower() in path.lower():
            return True
    
    # If it's just a filename without directory separators, likely not a hardcoded path
    if '\\' not in path and '/' not in path and not path.startswith(('C:', 'D:', 'E:')):
        return True
        
    return False

def main():
    """Main function to find and display hardcoded paths."""
    directory = os.path.dirname(os.path.abspath(__file__))
    
    print("🔍 HARDCODED PATH FINDER")
    print("=" * 50)
    print(f"Scanning directory: {directory}")
    print()
    
    results = find_hardcoded_paths(directory)
    
    if not results:
        print("✅ No hardcoded paths found!")
        return
    
    print(f"🚨 Found {len(results)} hardcoded paths:")
    print()
    
    # Group by file for better readability
    files_with_paths = {}
    for result in results:
        file_path = result['file']
        if file_path not in files_with_paths:
            files_with_paths[file_path] = []
        files_with_paths[file_path].append(result)
    
    # Display results grouped by file
    for file_path, file_results in sorted(files_with_paths.items()):
        print(f"📁 {file_path}")
        for result in file_results:
            print(f"   Line {result['line']:3d}: {result['path']}")
            print(f"            → {result['full_line'][:80]}...")
        print()
    
    # Summary
    print("📊 SUMMARY:")
    print(f"   Files with hardcoded paths: {len(files_with_paths)}")
    print(f"   Total hardcoded paths found: {len(results)}")
    
    # Show most common path patterns
    path_counts = {}
    for result in results:
        path = result['path']
        # Extract the root directory pattern
        if '\\' in path:
            root = path.split('\\')[0]
        elif '/' in path:
            root = path.split('/')[0]
        else:
            root = path
            
        path_counts[root] = path_counts.get(root, 0) + 1
    
    if path_counts:
        print("\n🎯 Most common path patterns:")
        for pattern, count in sorted(path_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"   {pattern}: {count} occurrences")

if __name__ == "__main__":
    main()
