#!/bin/bash
# Build PyTorch from source with Blackwell (sm_120) support
# For NVIDIA RTX PRO 6000 Blackwell Workstation Edition

set -e

echo "=== PyTorch Build for Blackwell (sm_120) ==="
echo "This will take 1-2+ hours and requires ~30GB disk space"
echo ""

# Check if conda environment is active
if [[ -z "$CONDA_PREFIX" ]]; then
    echo "Error: Please activate a conda environment first"
    echo "  conda activate video-tools"
    exit 1
fi

# Install build dependencies
echo "Installing build dependencies..."
conda install -y cmake ninja

# Set build directory
BUILD_DIR="$HOME/pytorch-build"
mkdir -p "$BUILD_DIR"
cd "$BUILD_DIR"

# Clone PyTorch if not already cloned
if [ ! -d "pytorch" ]; then
    echo "Cloning PyTorch repository..."
    git clone --recursive https://github.com/pytorch/pytorch
    cd pytorch
else
    echo "PyTorch already cloned, updating..."
    cd pytorch
    git fetch origin
    git checkout main
    git pull
    git submodule sync
    git submodule update --init --recursive
fi

# Set environment variables for Blackwell build
export TORCH_CUDA_ARCH_LIST="12.0"
export CMAKE_PREFIX_PATH="${CONDA_PREFIX}"
export USE_CUDA=1
export USE_CUDNN=1
export USE_NCCL=1
export USE_DISTRIBUTED=1
export BUILD_TEST=0
export MAX_JOBS=$(nproc)

echo ""
echo "Build configuration:"
echo "  TORCH_CUDA_ARCH_LIST: $TORCH_CUDA_ARCH_LIST"
echo "  CMAKE_PREFIX_PATH: $CMAKE_PREFIX_PATH"
echo "  MAX_JOBS: $MAX_JOBS"
echo ""

# Clean previous build
echo "Cleaning previous build..."
python setup.py clean 2>/dev/null || true

# Build PyTorch
echo "Building PyTorch (this will take a while)..."
pip install -r requirements.txt
python setup.py develop

echo ""
echo "=== Build Complete ==="
echo "PyTorch with Blackwell (sm_120) support is now installed in your conda environment."
echo ""
echo "Test with:"
echo "  python -c \"import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0))\""
