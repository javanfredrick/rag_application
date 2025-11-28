"""
WSGI wrapper for FastAPI to run on Vercel.

Vercel's Python runtime expects a WSGI application. FastAPI is ASGI,
so we use asgiref to convert it.
"""

from api import app
from asgiref.wsgi import WsgiToAsgi

# Convert FastAPI (ASGI) app to WSGI for Vercel
wsgi_app = WsgiToAsgi(app)
