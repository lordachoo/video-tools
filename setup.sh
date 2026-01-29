#!/bin/bash
# Setup script for video-tools conda environment

set -e

echo "=== Video Tools Setup ==="

# Check if conda is available
if ! command -v conda &> /dev/null; then
    echo "Conda not found. Installing Miniconda..."
    
    # Download Miniconda
    wget -q https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O /tmp/miniconda.sh
    
    # Install Miniconda
    bash /tmp/miniconda.sh -b -p $HOME/miniconda3
    
    # Initialize conda
    $HOME/miniconda3/bin/conda init bash
    
    # Clean up
    rm /tmp/miniconda.sh
    
    echo ""
    echo "Miniconda installed! Please run: source ~/.bashrc"
    echo "Then run this script again to create the environment."
    exit 0
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if environment exists
if conda env list | grep -q "^video-tools "; then
    echo "Environment 'video-tools' already exists. Removing..."
    conda env remove -n video-tools -y
fi

# Clean any corrupted packages
echo "Cleaning conda cache..."
conda clean --packages --tarballs -y 2>/dev/null || true

# Create fresh environment
echo "Creating conda environment 'video-tools'..."
conda env create -f "$SCRIPT_DIR/environment.yml"

# Install PyTorch with CUDA support via pip (more reliable than conda for CUDA)
echo "Installing PyTorch with CUDA support..."
conda run -n video-tools pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu124

echo ""
echo "=== Setup Complete ==="
echo "Activate the environment with: conda activate video-tools"
echo ""
echo "Usage:"
echo "  python download_video.py <URL>"
echo "  python transcribe_video.py <video.mp4>"
