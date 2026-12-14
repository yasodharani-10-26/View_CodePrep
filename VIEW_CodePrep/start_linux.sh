#!/bin/sh
# Start CodePrep on port 8080. Run with sudo so student programs are isolated
# in a separate low-privilege user (recommended for exams).
cd "$(dirname "$0")"
exec python3 server.py --port 8080
