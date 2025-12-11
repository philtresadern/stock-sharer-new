"""
WSGI entry point for PythonAnywhere deployment
"""
from app import server as application

if __name__ == "__main__":
    application.run()
