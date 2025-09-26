#!/usr/bin/env python3
"""
Legacy main.py - redirects to the proper MCP server.
Use `python -m ollamamcp.server` instead for the MCP server.
"""

from ollamamcp.server import main

if __name__ == "__main__":
    print("🔀 Redirecting to MCP server...")
    print("💡 Use 'python -m ollamamcp.server' directly next time")
    main()