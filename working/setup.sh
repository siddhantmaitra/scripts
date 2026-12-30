#!/usr/bin/env bash
set -eu

# ANSI color codes
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No color

# Function to print colored messages
print_info() {
    echo -e "${GREEN}[INFO] $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}[WARN] $1${NC}"
}

print_error() {
    echo -e "${RED}[ERROR] $1${NC}"
}

check_and_install() {
    for tool in "$@"; do
        if command -v "$tool" >/dev/null 2>&1; then
            print_info "$tool is already installed."
        else
            print_warning "$tool is not installed, installing it..."
            sudo pacman -Sy "$tool" --noconfirm
            if command -v "$tool" >/dev/null 2>&1; then
                print_info "$tool has been installed successfully."
            else
                print_error "There was a problem installing $tool. Please try again."
            fi
        fi
    done
}
check_and_install ansible chezmoi figlet
figlet -ct " Archbox Setup Script" 

# Clone the git repository
print_info "Cloning 'device-setup' repository..."
if [ -d ~/.config/device-setup ]; then
    rm -rf ~/.config/device-setup
fi

git clone "https://github.com/siddhantmaitra/device-setup.git" ~/.config/device-setup

cd ~/.config/device-setup
# Run ansible playbook
print_info "Running ansible playbook..."
ansible-galaxy install -r requirements.yml
ansible-playbook -v -K --ask-vault-pass playbook.yml --tags "mirrors,upgrade,all" -e ansible_python_interpreter=/usr/bin/python3

# Return to home directory
cd ~

# Finishing messages
print_info "Setup script finished execution..."

