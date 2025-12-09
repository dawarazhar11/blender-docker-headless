# Blender 5.0 Headless Docker Image with NVIDIA GPU Support

A Docker image for headless Blender 5.0 rendering with full NVIDIA GPU support (CUDA). Perfect for render farms, CI/CD pipelines, automated rendering workflows, and **synthetic data generation for machine learning**.

## Use Cases

### Synthetic Data Generation for ML/AI
- **YOLO Object Detection**: Generate thousands of annotated training images with perfect bounding boxes, segmentation masks, and labels
- **Instance Segmentation**: Create pixel-perfect masks for each object in procedurally generated scenes
- **Pose Estimation**: Render humans/objects with known 3D joint positions for ground truth annotations
- **Depth Estimation**: Export depth maps alongside RGB renders for depth prediction models

### Industrial & Manufacturing
- **Assembly Line Simulation**: Generate synthetic images of parts, assemblies, and defects for quality control AI
- **Robotic Vision Training**: Create diverse viewpoints of objects for pick-and-place robot training
- **Defect Detection**: Render parts with synthetic defects (scratches, dents, missing components) for anomaly detection
- **Digital Twin Visualization**: Render factory layouts and equipment configurations

### Domain Randomization
- Randomize lighting, backgrounds, textures, and camera angles to improve model generalization
- Generate rare edge cases that are difficult to capture in real-world data
- Create perfectly balanced datasets with controlled class distributions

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

## Synthetic Data Generation Example

Here's a simple example of generating YOLO training data with bounding box annotations:

```python
import bpy
import json
import random
import mathutils

def get_2d_bbox(obj, scene, camera):
    """Get 2D bounding box of object in normalized coordinates (YOLO format)"""
    # Get object's bounding box corners in world space
    bbox_corners = [obj.matrix_world @ mathutils.Vector(corner) for corner in obj.bound_box]

    # Project to 2D
    render = scene.render
    coords_2d = []
    for corner in bbox_corners:
        co_2d = bpy_extras.object_utils.world_to_camera_view(scene, camera, corner)
        coords_2d.append((co_2d.x, 1 - co_2d.y))  # Flip Y for image coordinates

    # Get bounding box
    xs = [c[0] for c in coords_2d]
    ys = [c[1] for c in coords_2d]

    x_center = (min(xs) + max(xs)) / 2
    y_center = (min(ys) + max(ys)) / 2
    width = max(xs) - min(xs)
    height = max(ys) - min(ys)

    return x_center, y_center, width, height

def generate_training_sample(output_dir, sample_id, class_id=0):
    """Generate one training image with YOLO annotations"""
    scene = bpy.context.scene
    camera = scene.camera

    # Randomize object position/rotation
    obj = bpy.data.objects['Cube']
    obj.location = (random.uniform(-2, 2), random.uniform(-2, 2), random.uniform(0, 2))
    obj.rotation_euler = (random.uniform(0, 3.14), random.uniform(0, 3.14), random.uniform(0, 3.14))

    # Randomize lighting
    light = bpy.data.objects['Light']
    light.location = (random.uniform(-5, 5), random.uniform(-5, 5), random.uniform(3, 8))
    light.data.energy = random.uniform(500, 1500)

    # Render image
    scene.render.filepath = f"{output_dir}/images/{sample_id:06d}.png"
    bpy.ops.render.render(write_still=True)

    # Generate YOLO annotation
    bbox = get_2d_bbox(obj, scene, camera)
    annotation = f"{class_id} {bbox[0]:.6f} {bbox[1]:.6f} {bbox[2]:.6f} {bbox[3]:.6f}"

    with open(f"{output_dir}/labels/{sample_id:06d}.txt", 'w') as f:
        f.write(annotation)

# Generate 1000 training samples
import bpy_extras.object_utils
for i in range(1000):
    generate_training_sample("/workspace/dataset", i)
    print(f"Generated sample {i+1}/1000")
```

## License

This project is provided as-is for rendering purposes. Blender is licensed under GPL. NVIDIA CUDA is subject to NVIDIA's license terms.

## Credits

Based on [HaiyiMei/blender-docker-headless](https://github.com/HaiyiMei/blender-docker-headless), updated for Blender 5.0 and CUDA 12.4.
