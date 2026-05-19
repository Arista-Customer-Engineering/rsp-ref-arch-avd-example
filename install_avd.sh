#!/bin/bash

# Python Comapatibility Check
if ! command -v python3.12 -V &> /dev/null
then
    echo "Install script requires Python3.12"
    exit 1
fi

# Setup Virtual Environment if Required
if [[ "$VIRTUAL_ENV" != "" ]]
then
  INVENV=1
else
    echo "Creating Python Virtual Environment"
    python3.12 -m venv .venv
fi
source .venv/bin/activate

# Install Ansible
pip install ansible-core==2.16.7 certifi

# Setup Certificates within the VENV for Ansible Galaxy
CERT_PATH=$(python -m certifi)
export SSL_CERT_FILE=${CERT_PATH}
export REQUESTS_CA_BUNDLE=${CERT_PATH}

# Install AVD
ansible-galaxy collection install arista.avd -p collections/
ansible-galaxy collection install -U arista.avd
ARISTA_AVD_DIR=$(ansible-galaxy collection list arista.avd --format yaml | head -1 | cut -d: -f1)
pip3 install -r ${ARISTA_AVD_DIR}/arista/avd/requirements.txt
pip3 install ruamel-yaml
pip3 install black
# Fix bad dependency pinning
pip3 install md-toc==8.2.3
# Used for deploying via HTTPS webserver
pip3 install paramiko
