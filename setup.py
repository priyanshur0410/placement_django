#!/usr/bin/env python3
"""
setup.py — One-click setup script for PythonAnywhere
Run once after uploading the project:
    python setup.py
"""
import os, sys, subprocess

BASE = os.path.dirname(os.path.abspath(__file__))
MANAGE = os.path.join(BASE, 'manage.py')

def run(cmd):
    print(f'\n>>> {cmd}')
    result = subprocess.run(cmd, shell=True, cwd=BASE)
    if result.returncode != 0:
        print(f'ERROR: command failed: {cmd}')
        sys.exit(1)

print('=' * 55)
print('  Campus Placement Portal — Setup Script')
print('=' * 55)

# 1. Install dependencies
run('pip install -r requirements.txt')

# 2. Run migrations (creates db.sqlite3 automatically)
run(f'python {MANAGE} migrate')

# 3. Collect static files
run(f'python {MANAGE} collectstatic --noinput')

# 4. Create superuser (admin account)
print('\n' + '=' * 55)
print('  Create Admin (Superuser) Account')
print('=' * 55)
run(f'python {MANAGE} createsuperuser')

print('\n' + '=' * 55)
print('  Setup Complete!')
print('  - Reload your web app on PythonAnywhere')
print('  - Visit /admin/ with your superuser credentials')
print('=' * 55)
