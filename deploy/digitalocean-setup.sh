#!/bin/bash

# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker ubuntu

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.1/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Create project directory
mkdir -p stock-pattern-bot
cd stock-pattern-bot

# NOTE: You would clone the repo here or copy files
# git clone ...

echo "✅ DigitalOcean Droplet Setup Complete! Please copy project files and run 'docker-compose up -d'"
