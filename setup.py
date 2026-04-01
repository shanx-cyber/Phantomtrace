"""
PhantomTrace — Setup Script
Run this ONCE to build all databases
by Shanx
"""
import os
import sys
import sqlite3

print("""
╔═══════════════════════════════════════════════════════════╗
║        PHANTOMTRACE — SETUP & DATABASE BUILDER            ║
║                    by  S H A N X                          ║
╚═══════════════════════════════════════════════════════════╝
""")

# Install dependencies
print("[*] Installing dependencies...")
os.system("py -m pip install rich requests Pillow reportlab -q")
print("[✓] Dependencies installed")

# Create directories
os.makedirs("databases", exist_ok=True)
os.makedirs("reports", exist_ok=True)
print("[✓] Directories created")

# Build phone database
print("\n[*] Building phone prefix database...")
exec(open("build_phone_db.py").read())

# Build platforms database
print("\n[*] Building platform fingerprint database...")
exec(open("build_platforms_db.py").read())

# Build disposable email database
print("\n[*] Building disposable email database...")
exec(open("email_engine.py").read())
build_disposable_db()

print("""
╔═══════════════════════════════════════════════════════════╗
║              SETUP COMPLETE — READY TO HUNT               ║
║                                                           ║
║  Run: python phantomtrace.py                              ║
╚═══════════════════════════════════════════════════════════╝
""")
