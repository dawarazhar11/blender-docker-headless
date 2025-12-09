# Blender 5.0 Headless Docker Image with NVIDIA GPU Support

A Docker image for headless Blender 5.0 rendering with full NVIDIA GPU support (CUDA). Perfect for render farms, CI/CD pipelines, and automated rendering workflows.

## Features

- Blender 5.0.0 with headless rendering support
- NVIDIA CUDA 12.4.1 for GPU-accelerated Cycles rendering
- EEVEE rendering support
- EGL-based headless rendering (no X11 required)
- Optimized for WSL2 and Linux environments

## Quick Start

### Prerequisites

- Docker or Podman
- NVIDIA GPU with driver 525+
- NVIDIA Container Toolkit installed

### For Podman on WSL2

1. Install NVIDIA Container Toolkit in Podman machine:
```bash
podman machine ssh "curl -s -L https://nvidia.github.io/libnvidia-container/stable/rpm/nvidia-container-toolkit.repo | sudo tee /etc/yum.repos.d/nvidia-container-toolkit.repo"
podman machine ssh "sudo dnf install -y nvidia-container-toolkit"
podman machine ssh "sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml"
```

2. Build the image:
```bash
podman build -t blender-headless:5.0-cuda12.4 .
```

3. Run a test render:
```bash
podman run --rm --device nvidia.com/gpu=all --security-opt=label=disable \
  -v $(pwd):/workspace blender-headless:5.0-cuda12.4 \
  blender -b --python /workspace/render_cycles_gpu.py
```

### For Docker

1. Build the image:
```bash
docker build -t blender-headless:5.0-cuda12.4 .
```

2. Run with GPU support:
```bash
docker run --rm --gpus all -v $(pwd):/workspace blender-headless:5.0-cuda12.4 \
  blender -b --python /workspace/render_cycles_gpu.py
```

## Usage Examples

### Render a .blend file with Cycles GPU
```bash
podman run --rm --device nvidia.com/gpu=all --security-opt=label=disable \
  -v /path/to/project:/workspace blender-headless:5.0-cuda12.4 \
  blender -b /workspace/scene.blend -o /workspace/output_ -f 1
```

### Render animation frames
```bash
podman run --rm --device nvidia.com/gpu=all --security-opt=label=disable \
  -v /path/to/project:/workspace blender-headless:5.0-cuda12.4 \
  blender -b /workspace/scene.blend -o /workspace/frames/frame_ -s 1 -e 250 -a
```

### Run custom Python script
```bash
podman run --rm --device nvidia.com/gpu=all --security-opt=label=disable \
  -v /path/to/project:/workspace blender-headless:5.0-cuda12.4 \
  blender -b --python /workspace/your_script.py
```

## Included Test Scripts

### render_cycles_gpu.py
Tests Cycles GPU rendering with CUDA. Creates a simple scene with a cube, camera, and light, then renders at 1920x1080.

### render_eevee.py
Tests EEVEE rendering. Same scene setup as Cycles test.

## Build Arguments

You can customize the build:

```bash
podman build \
  --build-arg BLENDER_VERSION=5.0.0 \
  --build-arg UBUNTU_CUDA_VERSION=12.4.1-cudnn-devel-ubuntu22.04 \
  -t blender-headless:custom .
```

## GPU Support Notes

- **CUDA**: Fully supported for Cycles rendering
- **OptiX**: Not available in WSL2 (RTX ray tracing falls back to CUDA)
- **EEVEE**: Uses GPU via EGL for rasterization

## Troubleshooting

### CDI device not found
Regenerate the CDI specification:
```bash
podman machine ssh "sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml"
```

### EGL errors on exit
The EGL_BAD_MATCH errors on container exit are harmless cleanup messages and don't affect rendering.

### GPU not detected
Verify GPU access:
```bash
podman run --rm --device nvidia.com/gpu=all --security-opt=label=disable \
  blender-headless:5.0-cuda12.4 nvidia-smi
```

## License

This project is provided as-is for rendering purposes. Blender is licensed under GPL. NVIDIA CUDA is subject to NVIDIA's license terms.

## Credits

Based on [HaiyiMei/blender-docker-headless](https://github.com/HaiyiMei/blender-docker-headless), updated for Blender 5.0 and CUDA 12.4.
