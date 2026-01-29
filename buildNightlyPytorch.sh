#!/bin/bash
# 2. Clone PyTorch
cd ~
git clone --recursive https://github.com/pytorch/pytorch
cd pytorch
git checkout main  # or a specific release tag
git submodule sync
git submodule update --init --recursive
# 3. Set environment for Blackwell
export TORCH_CUDA_ARCH_LIST="10.0"
export CMAKE_PREFIX_PATH=${CONDA_PREFIX:-"$(dirname $(which conda))/../"}
export USE_CUDA=1
export USE_CUDNN=1
# 4. Build (takes 1-2+ hours)
python setup.py develop
