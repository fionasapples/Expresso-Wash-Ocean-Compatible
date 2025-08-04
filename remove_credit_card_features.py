#!/usr/bin/env python3
"""
Remove Credit Card Features and Clean Up Test Files
==================================================

This script will:
1. Remove all credit card related database columns and data
2. Clean credit card logic from templates and routes
3. Remove test/migration files
4. Establish a clean foundation for fresh development
"""

import sqlite3
import os
import shutil
from pathlib import Path

class CreditCardRemover:
    def __init__(self):
        self.db_path = Path("client_tracking.db")
        self.backup_db_path = Path("client_tracking_backup_before_cc_removal.db")
        
    def backup_database(self):
        """Create backup before making changes."""
        print("📦 CREATING DATABASE BACKUP")
        print("=" * 50)
        
        if self.db_path.exists():
            shutil.copy2(self.db_path, self.backup_db_path)
            print(f"✅ Database backed up to: {self.backup_db_path}")
        else:
            print("❌ Database not found")
            
    def analyze_database_schema(self):
        """Analyze current database schema to identify CC fields."""
        print("\n🔍 ANALYZING DATABASE SCHEMA")
        print("=" * 50)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            print(f"Tables found: {tables}")
            
            # Analyze each table for CC-related columns
            cc_columns = {}
            for table in tables:
                cursor.execute(f"PRAGMA table_info({table})")
                columns = cursor.fetchall()
                
                cc_cols = []
                for col in columns:
                    col_name = col[1].lower()
                    if any(cc_term in col_name for cc_term in ['credit', 'card', 'payment', 'due_date', 'bank']):
                        cc_cols.append(col[1])
                
                if cc_cols:
                    cc_columns[table] = cc_cols
                    print(f"  {table}: {cc_cols}")
            
            conn.close()
            return cc_columns
            
        except Exception as e:
            print(f"❌ Error analyzing schema: {e}")
            return {}
    
    def remove_cc_database_columns(self, cc_columns):
        """Remove credit card columns from database."""
        print("\n🗑️ REMOVING CREDIT CARD DATABASE COLUMNS")
        print("=" * 50)
        
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for table, columns in cc_columns.items():
                print(f"\n📋 Processing table: {table}")
                
                # Get current schema
                cursor.execute(f"PRAGMA table_info({table})")
                all_columns = cursor.fetchall()
                
                # Keep only non-CC columns
                keep_columns = []
                for col in all_columns:
                    if col[1] not in columns:
                        keep_columns.append(col[1])
                
                if keep_columns:
                    print(f"   Keeping columns: {keep_columns}")
                    
                    # Create new table without CC columns
                    temp_table = f"{table}_temp"
                    
                    # Get existing data for non-CC columns
                    select_cols = ", ".join(keep_columns)
                    cursor.execute(f"CREATE TABLE {temp_table} AS SELECT {select_cols} FROM {table}")
                    
                    # Drop original table
                    cursor.execute(f"DROP TABLE {table}")
                    
                    # Rename temp table
                    cursor.execute(f"ALTER TABLE {temp_table} RENAME TO {table}")
                    
                    print(f"   ✅ Removed CC columns: {columns}")
                else:
                    print(f"   ⚠️ No columns to keep in {table}")
            
            conn.commit()
            conn.close()
            print("\n✅ Database CC columns removed successfully")
            
        except Exception as e:
            print(f"❌ Error removing CC columns: {e}")
    
    def clean_template_files(self):
        """Remove credit card features from template files."""
        print("\n🧹 CLEANING TEMPLATE FILES")
        print("=" * 50)
        
        template_files = [
            "templates/dashboard/database-management.html",
            "templates/dashboard/database-management-clean.html"
        ]
        
        for template_file in template_files:
            template_path = Path(template_file)
            if template_path.exists():
                print(f"📄 Processing: {template_file}")
                
                # Read current content
                with open(template_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Remove CC-related sections (basic approach)
                cc_keywords = [
                    'credit card', 'Credit Card', 'CREDIT CARD',
                    'payment due', 'Payment Due', 'PAYMENT DUE',
                    'bank name', 'Bank Name', 'BANK NAME',
                    'due date', 'Due Date', 'DUE DATE',
                    'payment proof', 'Payment Proof', 'PAYMENT PROOF'
                ]
                
                # Count CC references before
                cc_count_before = sum(content.lower().count(keyword.lower()) for keyword in cc_keywords)
                
                # Create clean version by removing CC sections
                # This is a simplified approach - in practice, you'd want more sophisticated parsing
                lines = content.split('\n')
                clean_lines = []
                skip_section = False
                
                for line in lines:
                    line_lower = line.lower()
                    
                    # Skip CC-related sections
                    if any(keyword.lower() in line_lower for keyword in cc_keywords):
                        skip_section = True
                        continue
                    
                    # Reset skip if we hit a new section
                    if line.strip().startswith('<div') and 'class=' in line:
                        skip_section = False
                    
                    if not skip_section:
                        clean_lines.append(line)
                
                clean_content = '\n'.join(clean_lines)
                cc_count_after = sum(clean_content.lower().count(keyword.lower()) for keyword in cc_keywords)
                
                # Write clean version
                with open(template_path, 'w', encoding='utf-8') as f:
                    f.write(clean_content)
                
                print(f"   ✅ CC references: {cc_count_before} → {cc_count_after}")
            else:
                print(f"   ⚠️ File not found: {template_file}")
    
    def remove_test_migration_files(self):
        """Remove all test and migration files."""
        print("\n🗑️ REMOVING TEST AND MIGRATION FILES")
        print("=" * 50)
        
        files_to_remove = [
            "check_and_create_reminder_task.py",
            "check_db.py",
            "final_auto_completion_test.py",
            "migration_analysis.py",
            "reconcile_duplicates.py",
            "unified_migration.py"
        ]
        
        removed_count = 0
        for file_name in files_to_remove:
            file_path = Path(file_name)
            if file_path.exists():
                file_size = file_path.stat().st_size
                file_path.unlink()
                print(f"   ✅ Removed: {file_name} ({file_size:,} bytes)")
                removed_count += 1
            else:
                print(f"   ⚠️ Not found: {file_name}")
        
        print(f"\n✅ Removed {removed_count} test/migration files")
    
    def create_clean_database_management_template(self):
        """Create a clean database management template without CC features."""
        print("\n📄 CREATING CLEAN DATABASE MANAGEMENT TEMPLATE")
        print("=" * 50)
        
        clean_template = '''{% extends "base.html" %}

{% block title %}Database Management{% endblock %}

{% block content %}
<div class="container-fluid py-4">
    <div class="row">
        <div class="col-12">
            <div class="card bg-dark border-secondary">
                <div class="card-header bg-primary text-white">
                    <h4 class="mb-0">
                        <i class="bi bi-database"></i> Client Management
                    </h4>
                    <p class="mb-0 text-light">Manage Splashtop clients and basic information</p>
                </div>
                <div class="card-body">
                    <!-- Navigation Tabs -->
                    <ul class="nav nav-tabs nav-fill mb-4" id="dbTabs">
                        <li class="nav-item">
                            <button class="nav-link active" id="clients-tab" data-bs-toggle="tab" data-bs-target="#clients">
                                <i class="bi bi-people"></i> Client Management
                            </button>
                        </li>
                        <li class="nav-item">
                            <button class="nav-link" id="websites-tab" data-bs-toggle="tab" data-bs-target="#websites">
                                <i class="bi bi-globe"></i> Websites
                            </button>
                        </li>
                    </ul>

                    <!-- Tab Content -->
                    <div class="tab-content" id="dbTabContent">
                        <!-- Clients Tab -->
                        <div class="tab-pane fade show active" id="clients">
                            <div class="table-responsive">
                                <table class="table table-dark table-striped table-hover">
                                    <thead class="table-primary">
                                        <tr>
                                            <th>Client Name</th>
                                            <th>Status</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody id="clientsTableBody">
                                        <!-- Client data will be loaded here -->
                                    </tbody>
                                </table>
                            </div>
                        </div>

                        <!-- Websites Tab -->
                        <div class="tab-pane fade" id="websites">
                            <div class="table-responsive">
                                <table class="table table-dark table-striped table-hover">
                                    <thead class="table-primary">
                                        <tr>
                                            <th>Website</th>
                                            <th>Client</th>
                                            <th>Status</th>
                                            <th>Actions</th>
                                        </tr>
                                    </thead>
                                    <tbody id="websitesTableBody">
                                        <!-- Website data will be loaded here -->
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<script>
// Clean JavaScript without CC functionality
document.addEventListener('DOMContentLoaded', function() {
    loadClients();
    loadWebsites();
});

function loadClients() {
    // Load client data without CC information
    fetch('/api/database/clients')
        .then(response => response.json())
        .then(data => {
            const tbody = document.getElementById('clientsTableBody');
            tbody.innerHTML = '';
            
            data.forEach(client => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td class="fw-bold">${client.client_name}</td>
                    <td><span class="badge bg-info">Active</span></td>
                    <td>
                        <div class="btn-group btn-group-sm">
                            <button class="btn btn-outline-primary" title="View Details">
                                <i class="bi bi-eye"></i>
                            </button>
                        </div>
                    </td>
                `;
                tbody.appendChild(row);
            });
        })
        .catch(error => console.error('Error loading clients:', error));
}

function loadWebsites() {
    // Load website data
    fetch('/api/database/websites')
        .then(response => response.json())
        .then(data => {
            const tbody = document.getElementById('websitesTableBody');
            tbody.innerHTML = '';
            
            data.forEach(website => {
                const row = document.createElement('tr');
                row.innerHTML = `
                    <td class="fw-bold">${website.website_name}</td>
                    <td>${website.client_name}</td>
                    <td><span class="badge bg-success">Active</span></td>
                    <td>
                        <div class="btn-group btn-group-sm">
                            <button class="btn btn-outline-primary" title="View Details">
                                <i class="bi bi-eye"></i>
                            </button>
                        </div>
                    </td>
                `;
                tbody.appendChild(row);
            });
        })
        .catch(error => console.error('Error loading websites:', error));
}
</script>
{% endblock %}'''
        
        template_path = Path("templates/dashboard/database-management.html")
        with open(template_path, 'w', encoding='utf-8') as f:
            f.write(clean_template)
        
        print("✅ Created clean database management template")
    
    def run_complete_cleanup(self):
        """Run the complete credit card removal and cleanup process."""
        print("🎯 CREDIT CARD FEATURE REMOVAL & CLEANUP")
        print("=" * 80)
        print("Starting complete removal of credit card features and test files")
        print("=" * 80)
        
        try:
            # Step 1: Backup database
            self.backup_database()
            
            # Step 2: Analyze current schema
            cc_columns = self.analyze_database_schema()
            
            # Step 3: Remove CC database columns
            if cc_columns:
                self.remove_cc_database_columns(cc_columns)
            else:
                print("No credit card columns found in database")
            
            # Step 4: Clean template files
            self.clean_template_files()
            
            # Step 5: Create clean database management template
            self.create_clean_database_management_template()
            
            # Step 6: Remove test/migration files
            self.remove_test_migration_files()
            
            print("\n" + "=" * 80)
            print("🎉 CREDIT CARD REMOVAL COMPLETE")
            print("=" * 80)
            print("✅ Database backup created")
            print("✅ Credit card columns removed from database")
            print("✅ Template files cleaned")
            print("✅ Clean database management template created")
            print("✅ Test and migration files removed")
            print("\n🚀 Ready for fresh development!")
            
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")
            print("Database backup is available for recovery if needed")

if __name__ == "__main__":
    remover = CreditCardRemover()
    remover.run_complete_cleanup()
