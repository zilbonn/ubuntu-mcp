#!/usr/bin/env python3
"""
Simple Ubuntu MCP Server - Allows Claude to execute commands
"""

from flask import Flask, request, jsonify
import subprocess
import logging
from datetime import datetime

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def execute_command(command, timeout=300):
    """Execute a shell command with timeout"""
    try:
        logger.info(f"Executing: {command}")
        
        process = subprocess.Popen(
            command,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        try:
            stdout, stderr = process.communicate(timeout=timeout)
            return_code = process.returncode
            
            return {
                'success': return_code == 0,
                'output': stdout,
                'error': stderr,
                'return_code': return_code,
                'timestamp': datetime.now().isoformat()
            }
            
        except subprocess.TimeoutExpired:
            process.kill()
            return {
                'success': False,
                'error': f'Command timed out after {timeout} seconds',
                'output': '',
                'return_code': -1
            }
            
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        return {
            'success': False,
            'error': str(e),
            'output': '',
            'return_code': -1
        }

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'server': 'Ubuntu MCP Server',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/execute', methods=['POST'])
def execute():
    """Execute any command"""
    data = request.get_json()
    command = data.get('command', '')
    timeout = data.get('timeout', 300)
    
    if not command:
        return jsonify({'error': 'No command provided'}), 400
    
    result = execute_command(command, timeout)
    return jsonify(result)

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Ubuntu MCP Server')
    parser.add_argument('--port', type=int, default=5000, help='Port to run on')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    print(f"Starting Ubuntu MCP Server on {args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=args.debug)
