from flask import Flask, render_template_string, request, jsonify, Response
import json
from datetime import datetime
from autonomous_it_agent import AutonomousITAgent
import threading
import time
import re

app = Flask(__name__)

# Global agent instance
agent = None

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🤖 IT Help Desk Agent</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
            line-height: 1.6;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .dashboard {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .card {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            transition: transform 0.3s ease;
        }
        
        .card:hover {
            transform: translateY(-5px);
        }
        
        .card h3 {
            color: #667eea;
            margin-bottom: 15px;
            font-size: 1.3em;
        }
        
        .metric {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            border-bottom: 1px solid #eee;
        }
        
        .metric:last-child {
            border-bottom: none;
        }
        
        .metric-value {
            font-weight: bold;
            font-size: 1.1em;
        }
        
        .status-good { color: #28a745; }
        .status-warning { color: #ffc107; }
        .status-danger { color: #dc3545; }
        
        .chat-container {
            background: white;
            border-radius: 15px;
            padding: 25px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-bottom: 30px;
        }
        
        .chat-messages {
            height: 500px;
            overflow-y: auto;
            border: 1px solid #ddd;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            background: #f8f9fa;
            line-height: 1.7;
        }
        
        .message {
            margin-bottom: 20px;
            padding: 15px;
            border-radius: 12px;
            word-wrap: break-word;
            overflow-wrap: break-word;
        }
        
        .message.user {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            margin-left: 15%;
            box-shadow: 0 3px 10px rgba(102, 126, 234, 0.3);
        }
        
        .message.agent {
            background: white;
            margin-right: 15%;
            border: 1px solid #e9ecef;
            box-shadow: 0 3px 10px rgba(0,0,0,0.1);
        }
        
        .message.system {
            background: linear-gradient(135deg, #fff3cd, #ffeaa7);
            border-left: 4px solid #ffc107;
            margin: 10px auto;
            max-width: 80%;
            text-align: center;
            font-style: italic;
        }
        
        /* Enhanced message formatting */
        .message p {
            margin-bottom: 12px;
            line-height: 1.6;
        }
        
        .message p:last-child {
            margin-bottom: 0;
        }
        
        .response-list {
            margin: 15px 0;
            padding-left: 25px;
        }
        
        .response-list li {
            margin-bottom: 8px;
            line-height: 1.5;
        }
        
        .numbered-item {
            font-weight: 500;
        }
        
        .bullet-item {
            color: #495057;
        }
        
        .section-header {
            font-weight: bold;
            font-size: 1.1em;
            color: #495057;
            margin: 20px 0 10px 0;
            padding: 8px 12px;
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            border-radius: 0 8px 8px 0;
        }
        
        .alert {
            padding: 12px 16px;
            margin: 10px 0;
            border-radius: 8px;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        
        .alert-success {
            background: linear-gradient(135deg, #d4edda, #c3e6cb);
            color: #155724;
            border-left: 4px solid #28a745;
        }
        
        .alert-warning {
            background: linear-gradient(135deg, #fff3cd, #ffeaa7);
            color: #856404;
            border-left: 4px solid #ffc107;
        }
        
        .alert-error {
            background: linear-gradient(135deg, #f8d7da, #f5c6cb);
            color: #721c24;
            border-left: 4px solid #dc3545;
        }
        
        .input-group {
            display: flex;
            gap: 10px;
        }
        
        .input-group input {
            flex: 1;
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 25px;
            font-size: 16px;
            outline: none;
            transition: all 0.3s ease;
            font-family: inherit;
        }
        
        .input-group input:focus {
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        
        .btn {
            padding: 15px 30px;
            border: none;
            border-radius: 25px;
            font-size: 16px;
            cursor: pointer;
            transition: all 0.3s ease;
            font-weight: bold;
            font-family: inherit;
        }
        
        .btn-primary {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        }
        
        .btn-primary:hover {
            background: linear-gradient(135deg, #5a67d8, #6b46c1);
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4);
        }
        
        .btn-secondary {
            background: #6c757d;
            color: white;
        }
        
        .btn-secondary:hover {
            background: #5a6268;
        }
        
        .quick-actions {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        
        .quick-action-btn {
            padding: 18px;
            background: linear-gradient(135deg, #f8f9fa, #e9ecef);
            border: 2px solid #dee2e6;
            border-radius: 12px;
            cursor: pointer;
            transition: all 0.3s ease;
            text-align: center;
            font-weight: bold;
            font-size: 14px;
            color: #495057;
        }
        
        .quick-action-btn:hover {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            border-color: #667eea;
            transform: translateY(-3px);
            box-shadow: 0 8px 25px rgba(102, 126, 234, 0.3);
        }
        
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
        }
        
        .status-online { background: #28a745; }
        .status-busy { background: #ffc107; }
        .status-error { background: #dc3545; }
        
        /* Typing animation */
        .typing {
            display: inline-block;
            position: relative;
        }
        
        .typing::after {
            content: '';
            animation: typing 1.5s infinite;
        }
        
        @keyframes typing {
            0%, 60%, 100% { content: ''; }
            30% { content: '.'; }
        }
        
        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }
            
            .dashboard {
                grid-template-columns: 1fr;
            }
            
            .quick-actions {
                grid-template-columns: 1fr;
            }
            
            .input-group {
                flex-direction: column;
            }
            
            .message.user, .message.agent {
                margin-left: 5%;
                margin-right: 5%;
            }
        }

        /* Enhanced text formatting */
        .message strong {
            font-weight: bold;
            color: #2c3e50;
        }
        
        .message em {
            font-style: italic;
            color: #495057;
        }
        
        .message code {
            background: #f8f9fa;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            color: #d73a49;
            border: 1px solid #e1e4e8;
        }
        
        .response-list {
            margin: 15px 0;
            padding-left: 25px;
        }
        
        .response-list li {
            margin-bottom: 8px;
            line-height: 1.5;
        }
        
        .numbered-item {
            font-weight: 500;
        }
        
        .numbered-item::before {
            content: counter(list-item) ". ";
            counter-increment: list-item;
        }
        
        .bullet-item {
            color: #495057;
        }
        
        .section-header {
            font-weight: bold;
            font-size: 1.1em;
            color: #495057;
            margin: 20px 0 10px 0;
            padding: 8px 12px;
            background: linear-gradient(135deg, #f8f9fa, #e9ecef);
            border-left: 4px solid #667eea;
            border-radius: 0 8px 8px 0;
        }
        
        .alert {
            padding: 12px 16px;
            margin: 10px 0;
            border-radius: 8px;
            font-weight: 500;
            display: flex;
            align-items: center;
            gap: 10px;
            border-left: 4px solid;
        }
        
        .alert-success {
            background: linear-gradient(135deg, #d4edda, #c3e6cb);
            color: #155724;
            border-left-color: #28a745;
        }
        
        .alert-warning {
            background: linear-gradient(135deg, #fff3cd, #ffeaa7);
            color: #856404;
            border-left-color: #ffc107;
        }
        
        .alert-error {
            background: linear-gradient(135deg, #f8d7da, #f5c6cb);
            color: #721c24;
            border-left-color: #dc3545;
        }
        
        .message p {
            margin-bottom: 12px;
            line-height: 1.6;
        }
        
        .message p:last-child {
            margin-bottom: 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🤖 IT Help Desk Agent</h1>
            <p>Your intelligent system optimization companion</p>
        </div>
        
        <div class="dashboard">
            <div class="card">
                <h3>💻 System Status</h3>
                <div class="metric">
                    <span>OS:</span>
                    <span class="metric-value">{{ system_info.os_version }}</span>
                </div>
                <div class="metric">
                    <span>CPU:</span>
                    <span class="metric-value">{{ system_info.cpu_count }} cores</span>
                </div>
                <div class="metric">
                    <span>Memory:</span>
                    <span class="metric-value">{{ system_info.memory_gb }} GB</span>
                </div>
                <div class="metric">
                    <span>Status:</span>
                    <span class="status-indicator status-online"></span>
                    <span>Online</span>
                </div>
            </div>
            
            <div class="card">
                <h3>💾 Storage Health</h3>
                <div class="metric">
                    <span>Drive Type:</span>
                    <span class="metric-value">{{ system_info.disk_usage.drive_type }}</span>
                </div>
                <div class="metric">
                    <span>Used Space:</span>
                    <span class="metric-value">{{ system_info.disk_usage.percent_used }}%</span>
                </div>
                <div class="metric">
                    <span>Free Space:</span>
                    <span class="metric-value">{{ system_info.disk_usage.free_gb }} GB</span>
                </div>
            </div>
            
            <div class="card">
                <h3>⚙️ Automation Settings</h3>
                <div class="metric">
                    <span>Level:</span>
                    <span class="metric-value">{{ automation_level.title() }}</span>
                </div>
                <div class="metric">
                    <span>Actions Today:</span>
                    <span class="metric-value">{{ action_count }}</span>
                </div>
                <div class="metric">
                    <span>Last Action:</span>
                    <span class="metric-value">{{ last_action_time }}</span>
                </div>
            </div>
        </div>
        
        <div class="chat-container">
            <h3>💬 Chat with Your IT Agent</h3>
            
            <div class="chat-messages" id="chatMessages">
                <div class="message agent">
                    <div class="section-header">Welcome to Your IT Help Desk!</div>
                    <p>Hello! I'm your autonomous IT help desk assistant. I can:</p>
                    <ul class="response-list">
                        <li class="bullet-item">• Diagnose system issues automatically</li>
                        <li class="bullet-item">• Execute fixes and optimizations</li>
                        <li class="bullet-item">• Provide detailed system analysis</li>
                        <li class="bullet-item">• Learn your automation preferences</li>
                    </ul>
                    <div class="alert alert-success">
                        <span>✅ Ready to help!</span>
                    </div>
                </div>
            </div>
            
            <div class="input-group">
                <input type="text" id="userInput" placeholder="Ask me to diagnose issues, clean files, or optimize your system..." 
                       onkeypress="handleKeyPress(event)">
                <button class="btn btn-primary" onclick="sendMessage()">📤 Send</button>
            </div>
            
            <div class="quick-actions">
                <button class="quick-action-btn" onclick="quickAction('Please clean up my temporary files')">
                    🧹 Clean Temp Files
                </button>
                <button class="quick-action-btn" onclick="quickAction('Check my disk space usage')">
                    💾 Check Disk Space
                </button>
                <button class="quick-action-btn" onclick="quickAction('Optimize my system performance')">
                    ⚡ Optimize Performance
                </button>
                <button class="quick-action-btn" onclick="quickAction('Show me system diagnostics')">
                    🔍 System Diagnostics
                </button>
                <button class="quick-action-btn" onclick="quickAction('automation')">
                    ⚙️ Settings
                </button>
                <button class="quick-action-btn" onclick="quickAction('history')">
                    📋 Action History
                </button>
            </div>
        </div>
    </div>

    <script>
        let isProcessing = false;
        
        function addMessage(content, type = 'agent') {
            const chatMessages = document.getElementById('chatMessages');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${type}`;
            
            if (type === 'agent') {
                messageDiv.innerHTML = `<strong>🤖 IT Agent:</strong> ${content}`;
            } else if (type === 'user') {
                messageDiv.innerHTML = `<strong>👤 You:</strong> ${content}`;
            } else {
                messageDiv.innerHTML = `<strong>⚙️ System:</strong> <span class="typing">${content}</span>`;
            }
            
            chatMessages.appendChild(messageDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
        
        function quickAction(message) {
            document.getElementById('userInput').value = message;
            sendMessage();
        }
        
        async function sendMessage() {
            if (isProcessing) return;
            
            const input = document.getElementById('userInput');
            const message = input.value.trim();
            
            if (!message) return;
            
            isProcessing = true;
            input.value = '';
            
            // Add user message
            addMessage(message, 'user');
            
            // Show processing indicator
            addMessage('Analyzing your request...', 'system');
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                
                // Remove processing message
                const messages = document.querySelectorAll('.message.system');
                if (messages.length > 0) {
                    messages[messages.length - 1].remove();
                }
                
                // Add agent response
                addMessage(data.response, 'agent');
                
            } catch (error) {
                console.error('Error:', error);
                addMessage('Sorry, there was an error processing your request. Please try again.', 'agent');
            } finally {
                isProcessing = false;
            }
        }
        
        // Auto-refresh system info every 30 seconds
        setInterval(() => {
            fetch('/system_info')
                .then(response => response.json())
                .then(data => {
                    // Update dashboard with fresh data
                    updateDashboard(data);
                })
                .catch(error => console.error('Error updating system info:', error));
        }, 30000);
        
        function updateDashboard(data) {
            // Update system info in dashboard with fresh data
            try {
                // Update disk usage
                const diskElements = document.querySelectorAll('.metric-value');
                diskElements.forEach(element => {
                    if (element.textContent.includes('%')) {
                        // This would update disk usage percentage
                        // Implementation depends on specific element structure
                    }
                });
            } catch (e) {
                console.log('Dashboard update skipped:', e.message);
            }
        }
        
        // Add some initial helpful tips
        setTimeout(() => {
            addMessage(`
                <div class="section-header">💡 Quick Tips:</div>
                <ul class="response-list">
                    <li class="bullet-item">• Try: "clean temp files" for quick cleanup</li>
                    <li class="bullet-item">• Try: "system" for detailed diagnostics</li>
                    <li class="bullet-item">• Try: "automation" to adjust settings</li>
                </ul>
                <div class="alert alert-success">
                    <span>🚀 I'm ready to help optimize your system!</span>
                </div>
            `, 'agent');
        }, 2000);
    </script>
</body>
</html>
"""

def format_response_text(text):
    """Format plain text responses into clean HTML with markdown support"""
    if not text:
        return text
    
    import re
    
    # First, handle markdown formatting
    # Convert **bold text** to <strong>bold text</strong>
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    
    # Convert *italic text* to <em>italic text</em>
    text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
    
    # Convert `code` to <code>code</code>
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    
    # Split into lines and process each one
    lines = text.split('\n')
    formatted_lines = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Handle numbered lists
        if re.match(r'^\d+\.', line):
            # Extract the content after the number
            content = re.sub(r'^\d+\.\s*', '', line)
            formatted_lines.append(f'<li class="numbered-item">{content}</li>')
        
        # Handle bullet points
        elif line.startswith(('•', '-', '*', '·')):
            content = line.lstrip('•-*·').strip()
            formatted_lines.append(f'<li class="bullet-item">• {content}</li>')
        
        # Handle warnings and alerts
        elif any(keyword in line.lower() for keyword in ['warning', 'critical', 'error', 'alert', '⚠️']):
            formatted_lines.append(f'<div class="alert alert-warning">⚠️ {line}</div>')
        
        # Handle success messages
        elif any(keyword in line.lower() for keyword in ['success', 'completed', '✅', 'done']):
            formatted_lines.append(f'<div class="alert alert-success">✅ {line}</div>')
        
        # Handle error messages
        elif any(keyword in line.lower() for keyword in ['failed', 'error', '❌']):
            formatted_lines.append(f'<div class="alert alert-error">❌ {line}</div>')
        
        # Handle section headers (text followed by colon or ALL CAPS)
        elif line.isupper() or (len(line) < 60 and (line.endswith(':') or any(word in line.upper() for word in ['METHOD', 'TOOL', 'STEP', 'GUIDE', 'PROCESS']))):
            formatted_lines.append(f'<div class="section-header">{line}</div>')
        
        # Handle regular text
        else:
            # Break long lines for better readability
            if len(line) > 80:
                words = line.split()
                current_line = ""
                for word in words:
                    if len(current_line + " " + word) > 80:
                        formatted_lines.append(f'<p>{current_line}</p>')
                        current_line = word
                    else:
                        current_line += " " + word if current_line else word
                if current_line:
                    formatted_lines.append(f'<p>{current_line}</p>')
            else:
                formatted_lines.append(f'<p>{line}</p>')
    
    # Wrap lists in appropriate containers
    result = []
    in_list = False
    
    for line in formatted_lines:
        if line.startswith('<li'):
            if not in_list:
                result.append('<ul class="response-list">')
                in_list = True
            result.append(line)
        else:
            if in_list:
                result.append('</ul>')
                in_list = False
            result.append(line)
    
    if in_list:
        result.append('</ul>')
    
    return '\n'.join(result)

@app.route('/')
def home():
    global agent
    if agent is None:
        agent = AutonomousITAgent()
    
    system_info = agent.system_info
    automation_level = agent.automation_level
    action_count = len(agent.action_history)
    last_action_time = "Never"
    
    if agent.action_history:
        last_timestamp = agent.action_history[-1]['timestamp']
        last_action_time = datetime.fromisoformat(last_timestamp).strftime("%H:%M")
    
    return render_template_string(HTML_TEMPLATE, 
                                system_info=system_info,
                                automation_level=automation_level,
                                action_count=action_count,
                                last_action_time=last_action_time)

@app.route('/chat', methods=['POST'])
def chat():
    global agent
    if agent is None:
        return jsonify({'response': 'Agent not initialized'})
    
    data = request.get_json()
    user_message = data.get('message', '')
    
    # Classify intent
    intent = agent.classify_user_intent(user_message)
    
    if intent == 'action_request':
        # Handle action requests
        actions = agent.plan_actions(user_message)
        if actions:
            completed, failed = agent.execute_action_plan(actions)
            response = f"✅ Successfully completed {completed} actions"
            if failed > 0:
                response += f"\n⚠️ {failed} actions failed - check logs for details"
        else:
            response = "❓ I couldn't identify specific actions from your request.\n💡 Try being more specific (e.g., 'clean temp files', 'optimize disk')"
    
    elif user_message.lower() in ['system', 'system info']:
        # Show system info
        system_info = agent.show_system_info()
        response = "📊 Here's your current system information\n(check the dashboard above for real-time updates)"
    
    elif user_message.lower() == 'automation':
        agent.show_automation_menu()
        response = f"⚙️ Current automation level: **{agent.automation_level.title()}**\n\nAvailable levels:\n• Conservative - Ask before most actions\n• Moderate - Auto-perform safe actions\n• Aggressive - Auto-perform most actions\n\nUse 'set [level]' to change"
    
    elif user_message.lower() == 'history':
        agent.show_action_history()
        response = f"📋 Showing your recent action history\n({len(agent.action_history)} total actions performed)"
    
    elif user_message.lower().startswith('set '):
        level = user_message.lower().split('set ')[1].strip()
        agent.set_automation_level(level)
        response = f"✅ Automation level updated to: **{level.title()}**"
    
    else:
        # Handle information requests
        agent.handle_issue("auto", user_message)
        response = agent.send_message(user_message, stream=False)
        if response is None:
            response = "❌ Sorry, I encountered an error.\nPlease check your Ollama setup and try again."
    
    # Format the response for better display
    formatted_response = format_response_text(response)
    
    return jsonify({'response': formatted_response})

@app.route('/system_info')
def get_system_info():
    global agent
    if agent is None:
        return jsonify({'error': 'Agent not initialized'})
    
    # Refresh system info
    agent.system_info = agent.get_system_info()
    
    return jsonify({
        'os_version': agent.system_info['os_version'],
        'cpu_count': agent.system_info['cpu_count'],
        'memory_gb': agent.system_info['memory_gb'],
        'disk_usage': agent.system_info['disk_usage'],
        'automation_level': agent.automation_level,
        'action_count': len(agent.action_history)
    })

def run_flask_app():
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == '__main__':
    print("🚀 Starting IT Help Desk Web Interface...")
    print("📱 Open your browser to: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    
    # Start Flask app
    run_flask_app()