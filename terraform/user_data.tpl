#!/bin/bash

apt-get update -y
apt-get install -y python3.14-venv git

# Clone the latest pushed app directly onto the server
git clone --depth 1 --branch ${git_branch} ${repo_url} /opt/app
cd /opt/app

python3.14 -m venv venv
venv/bin/pip install --upgrade pip
venv/bin/pip install -r requirements.txt

# Run Uvicorn bound to all interface tp keep loggin away
venv/bin/uvicorn app.main:app --host 0.0.0.0 --port ${app_port} > /var/log/uvicorn.log 2>&1 &
