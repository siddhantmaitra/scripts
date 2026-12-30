#!/bin/sh
set -eu

USER_NAME=aur_builder
SUDOERS_FILE=/etc/sudoers.d/11-install-aur_builder

if [ "$(id -u)" -ne 0 ]; then
    echo "Run with sudo: sudo sh $0" >&2
    exit 1
fi

# Remove the sudo rule first, so it's gone even if userdel fails
rm -f "$SUDOERS_FILE"

if id "$USER_NAME" >/dev/null 2>&1; then
    userdel -r "$USER_NAME"
    echo "Removed user $USER_NAME"
else
    echo "User $USER_NAME does not exist, nothing to do"
fi
