"""
Quick start script for the Route Packet RL API.
"""

import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import and run the Flask app
from api.app import app

if __name__ == '__main__':
    print("=" * 60)
    print("Route Packet RL - Backend API Server")
    print("=" * 60)
    print("\nStarting server on http://localhost:5000")
    print("\nAvailable endpoints:")
    print("  GET  /api/health")
    print("  POST /api/topology/load")
    print("  POST /api/topology/save")
    print("  POST /api/training/start")
    print("  GET  /api/training/metrics/<session_id>")
    print("  POST /api/training/stop/<session_id>")
    print("  POST /api/policy/execute/<session_id>")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 60)
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5000)
