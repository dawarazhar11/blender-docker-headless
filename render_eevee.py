import bpy

# Set EEVEE engine (EEVEE Next in Blender 5.0)
bpy.context.scene.render.engine = "BLENDER_EEVEE"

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
bpy.context.scene.render.filepath = "/workspace/test_render_eevee.png"

# Render
print("Starting EEVEE render...")
bpy.ops.render.render(write_still=True)
print(f"Render complete! Output: {bpy.context.scene.render.filepath}")
