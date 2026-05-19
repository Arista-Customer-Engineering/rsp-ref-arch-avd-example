#!/bin/bash

ansible-playbook playbooks/build.yml -i inventory.yml
# Fix invalid client configurations for now
sed -i '' -e "s/network client$//g" intended/configs/*.cfg
# Remove trailing "end" since we're providing scripts that are pasted in by customers
sed -i '' -e "s/^end$//g" intended/configs/*.cfg
# Zip all configurations
cd intended/configs/
zip -vr configs.zip *.cfg -x "*.DS_Store"

# TODO: Add filter Route-maps in Use
