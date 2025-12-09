import bpy

def enable_gpu(device_type="CUDA"):
    """Enable GPU rendering for Cycles"""
    prefs = bpy.context.preferences
    cycles_prefs = prefs.addons['cycles'].preferences
    cycles_prefs.compute_device_type = device_type
    cycles_prefs.get_devices()

    for device in cycles_prefs.devices:
        device.use = True
        print(f"Enabled: {device.name} ({device.type})")

# Enable GPU - use OPTIX for RTX cards, CUDA for older
enable_gpu("CUDA")

# Configure Cycles engine
bpy.context.scene.render.engine = "CYCLES"
bpy.context.scene.cycles.device = "GPU"
bpy.context.scene.cycles.samples = 64
bpy.context.scene.cycles.use_denoising = True

# Clear scene and create test objects
bpy.ops.wm.read_factory_settings(use_empty=True)

# Add a cube
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))

# Add a camera
bpy.ops.object.camera_add(location=(5, -5, 5))
camera = bpy.context.object
camera.rotation_euler = (1.1, 0, 0.785)
bpy.context.scene.camera = camera

# Add a light
bpy.ops.object.light_add(type='POINT', location=(0, 0, 5))
light = bpy.context.object
light.data.energy = 1000

# Set render resolution
bpy.context.scene.render.resolution_x = 1920
bpy.context.scene.render.resolution_y = 1080
bpy.context.scene.render.resolution_percentage = 100

# Set output path
bpy.context.scene.render.filepath = "/workspace/test_render_cycles.png"

# Render
print("Starting Cycles GPU render...")
bpy.ops.render.render(write_still=True)
print(f"Render complete! Output: {bpy.context.scene.render.filepath}")
