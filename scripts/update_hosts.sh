#!/bin/bash
# Get Minikube IP
IP=$(minikube ip)

# Backup current hosts file
sudo cp /etc/hosts /etc/hosts.bak

# Remove old vmmanager.local entries
sudo sed -i '/vmmanager\.local/d' /etc/hosts

# Add current IP with vmmanager.local
echo "$IP vmmanager.local" | sudo tee -a /etc/hosts

echo "Updated /etc/hosts with vmmanager.local -> $IP"