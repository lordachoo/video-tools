#!/bin/bash

# Install PyTorch nightly with Blackwell (sm_100) support
# Skip torchaudio due to version conflicts - whisper doesn't need it
pip uninstall torch torchaudio -y 2>/dev/null
pip install --pre torch --index-url https://download.pytorch.org/whl/nightly/cu124
