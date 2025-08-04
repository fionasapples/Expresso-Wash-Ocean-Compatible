
/**
 * Expert-Level Browser API Debugging Tools
 * 
 * Usage in browser console:
 * - APIDebugger.testAllEndpoints()
 * - APIDebugger.diagnoseAdminToggle()
 * - APIDebugger.testReminderSystem()
 */

window.APIDebugger = {
    baseURL: 'http://localhost:8080',
    
    // Test all API endpoints with detailed analysis
    async testAllEndpoints() {
        console.log('🧪 TESTING ALL API ENDPOINTS');
        console.log('=' * 40);
        
        const endpoints = [
            { url: '/api/database/api/user/current', method: 'GET', name: 'Current User' },
            { url: '/api/database/api/system/settings/credit_card_reminders_enabled', method: 'GET', name: 'Get Settings' },
            { url: '/api/database/api/reminder/tasks', method: 'GET', name: 'Reminder Tasks' }
        ];
        
        for (const endpoint of endpoints) {
            console.log(`\n🌐 Testing: ${endpoint.name}`);
            console.log(`   URL: ${this.baseURL}${endpoint.url}`);
            
            try {
                const response = await fetch(`${this.baseURL}${endpoint.url}`, {
                    method: endpoint.method,
                    credentials: 'include',
                    headers: {
                        'Accept': 'application/json',
                        'Content-Type': 'application/json'
                    }
                });
                
                console.log(`   Status: ${response.status}`);
                console.log(`   Headers:`, Object.fromEntries(response.headers));
                
                const contentType = response.headers.get('content-type') || '';
                const responseText = await response.text();
                
                if (contentType.includes('application/json')) {
                    console.log('   ✅ Response is JSON');
                    try {
                        const data = JSON.parse(responseText);
                        console.log('   Data:', data);
                    } catch (e) {
                        console.error('   ❌ Invalid JSON despite content-type');
                        console.log('   Raw response:', responseText.substring(0, 200));
                    }
                } else if (contentType.includes('text/html') || responseText.startsWith('<!')) {
                    console.error('   ❌ Response is HTML (ROOT CAUSE OF ISSUE)');
                    console.log('   HTML Preview:', responseText.substring(0, 200));
                } else {
                    console.warn(`   ⚠️ Unknown content type: ${contentType}`);
                    console.log('   Response preview:', responseText.substring(0, 200));
                }
                
            } catch (error) {
                console.error(`   ❌ Exception:`, error);
            }
        }
    },
    
    // Diagnose admin toggle specifically
    async diagnoseAdminToggle() {
        console.log('🔍 DIAGNOSING ADMIN TOGGLE');
        console.log('=' * 30);
        
        // Test current user
        console.log('\n1. Testing current user endpoint...');
        try {
            const userResponse = await fetch(`${this.baseURL}/api/database/api/user/current`, {
                credentials: 'include'
            });
            console.log(`User API Status: ${userResponse.status}`);
            
            if (userResponse.ok) {
                const userData = await userResponse.json();
                console.log('User Data:', userData);
                console.log(`Is Admin: ${userData.is_admin}`);
            } else {
                console.error('User API failed:', await userResponse.text());
            }
        } catch (e) {
            console.error('User API exception:', e);
        }
        
        // Test settings endpoint
        console.log('\n2. Testing settings endpoint...');
        try {
            const settingsResponse = await fetch(`${this.baseURL}/api/database/api/system/settings/credit_card_reminders_enabled`, {
                credentials: 'include'
            });
            console.log(`Settings API Status: ${settingsResponse.status}`);
            
            if (settingsResponse.ok) {
                const settingsData = await settingsResponse.json();
                console.log('Settings Data:', settingsData);
            } else {
                console.error('Settings API failed:', await settingsResponse.text());
            }
        } catch (e) {
            console.error('Settings API exception:', e);
        }
        
        // Test toggle functionality
        console.log('\n3. Testing toggle functionality...');
        try {
            const toggleResponse = await fetch(`${this.baseURL}/api/database/api/system/settings/credit_card_reminders_enabled`, {
                method: 'PUT',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ value: 'false' })
            });
            console.log(`Toggle API Status: ${toggleResponse.status}`);
            
            if (toggleResponse.ok) {
                const toggleData = await toggleResponse.json();
                console.log('Toggle Data:', toggleData);
            } else {
                console.error('Toggle API failed:', await toggleResponse.text());
            }
        } catch (e) {
            console.error('Toggle API exception:', e);
        }
    },
    
    // Test reminder system
    async testReminderSystem() {
        console.log('📋 TESTING REMINDER SYSTEM');
        console.log('=' * 30);
        
        try {
            const response = await fetch(`${this.baseURL}/api/database/api/reminder/tasks`, {
                credentials: 'include'
            });
            console.log(`Reminder Tasks Status: ${response.status}`);
            
            if (response.ok) {
                const data = await response.json();
                console.log('Reminder Tasks Data:', data);
                console.log(`Number of tasks: ${data.tasks ? data.tasks.length : 0}`);
            } else {
                console.error('Reminder Tasks failed:', await response.text());
            }
        } catch (e) {
            console.error('Reminder Tasks exception:', e);
        }
    },
    
    // Manual admin toggle test
    async manualToggleTest() {
        console.log('🔄 MANUAL ADMIN TOGGLE TEST');
        console.log('=' * 30);
        
        // Get current state
        const currentState = await this.getCurrentToggleState();
        console.log(`Current state: ${currentState}`);
        
        // Toggle to opposite
        const newState = currentState === 'true' ? 'false' : 'true';
        const success = await this.setToggleState(newState);
        
        if (success) {
            console.log(`✅ Successfully toggled to: ${newState}`);
            
            // Verify the change
            const verifyState = await this.getCurrentToggleState();
            if (verifyState === newState) {
                console.log('✅ Toggle verification successful');
            } else {
                console.error(`❌ Toggle verification failed. Expected: ${newState}, Got: ${verifyState}`);
            }
        } else {
            console.error('❌ Toggle failed');
        }
    },
    
    async getCurrentToggleState() {
        try {
            const response = await fetch(`${this.baseURL}/api/database/api/system/settings/credit_card_reminders_enabled`, {
                credentials: 'include'
            });
            if (response.ok) {
                const data = await response.json();
                return data.value;
            }
        } catch (e) {
            console.error('Error getting toggle state:', e);
        }
        return null;
    },
    
    async setToggleState(value) {
        try {
            const response = await fetch(`${this.baseURL}/api/database/api/system/settings/credit_card_reminders_enabled`, {
                method: 'PUT',
                credentials: 'include',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ value: value })
            });
            return response.ok;
        } catch (e) {
            console.error('Error setting toggle state:', e);
            return false;
        }
    }
};

// Auto-run basic diagnostics
console.log('🚀 API Debugger loaded! Available commands:');
console.log('- APIDebugger.testAllEndpoints()');
console.log('- APIDebugger.diagnoseAdminToggle()');
console.log('- APIDebugger.testReminderSystem()');
console.log('- APIDebugger.manualToggleTest()');

// Run basic test automatically
APIDebugger.testAllEndpoints();
