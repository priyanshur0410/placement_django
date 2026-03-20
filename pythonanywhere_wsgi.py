# ============================================================
# WSGI configuration file for PythonAnywhere
#
# INSTRUCTIONS:
# 1. Go to PythonAnywhere → Web tab
# 2. Click the WSGI configuration file link
# 3. Delete everything and paste this entire file
# 4. Replace YOUR_USERNAME with your PythonAnywhere username
# 5. Click Save, then Reload
# ============================================================

import sys
import os

# ── 1. Add project to Python path ────────────────────────────
# Replace YOUR_USERNAME with your actual PythonAnywhere username
path = '/home/YOUR_USERNAME/placement_django'
if path not in sys.path:
    sys.path.insert(0, path)

# ── 2. Set Django settings module ────────────────────────────
os.environ['DJANGO_SETTINGS_MODULE'] = 'placement_system.settings'

# ── 3. Set production mode ───────────────────────────────────
os.environ['DEBUG'] = 'False'

# ── 4. Get the WSGI application ──────────────────────────────
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
