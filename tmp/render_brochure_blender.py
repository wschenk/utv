"""Photoreal Blender 5.2 Cycles/EEVEE brochure renderer for SCHENK Mk 5 GLB."""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

from cad.blender import load

PROJ = Path("/Users/wschenk/.gemini/antigravity/scratch/schenk-utv")
OUT_DIR = PROJ / "tmp" / "blender_renders"
GLB_PATH = OUT_DIR / "mk5_full.glb"


def _add_mat_noise_bump(bsdf, scale=40.0, strength=0.12):
    nt = bsdf.id_data
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    tex.inputs["Detail"].default_value = 8.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def _make_pbr_mat(name, base_color, roughness=0.5, metallic=0.0, noise_scale=0.0, bump_strength=0.1, color2=None):
    mat = bpy.data.materials.new(name)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if noise_scale > 0.0 and color2 is not None:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = noise_scale
        tex.inputs["Detail"].default_value = 10.0
        tex.inputs["Roughness"].default_value = 0.65
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[6].default_value = base_color
        mix.inputs[7].default_value = color2
        nt.links.new(tex.outputs["Fac"], mix.inputs[0])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    else:
        bsdf.inputs["Base Color"].default_value = base_color
        if noise_scale > 0.0:
            _add_mat_noise_bump(bsdf, noise_scale, bump_strength)
    return mat


def _set_sky_world(scene, sun_elev_deg=18.0, sun_rot_deg=45.0, strength=1.0, bg_color=None):
    world = bpy.data.worlds.new("world")
    scene.world = world
    nt = world.node_tree
    bg = nt.nodes["Background"]
    bg.inputs["Strength"].default_value = strength
    if bg_color is not None:
        bg.inputs["Color"].default_value = bg_color
        return
    sky = nt.nodes.new("ShaderNodeTexSky")
    for st in ("NISHITA", "PREETHAM"):
        try:
            sky.sky_type = st
            break
        except TypeError:
            continue
    if hasattr(sky, "sun_elevation"):
        sky.sun_elevation = math.radians(sun_elev_deg)
    if hasattr(sky, "sun_rotation"):
        sky.sun_rotation = math.radians(sun_rot_deg)
    if hasattr(sky, "air_density"):
        sky.air_density = 1.2
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])


def _link_box(name, loc, scale, mat, rot=(0.0, 0.0, 0.0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    return obj


def _link_cyl(name, loc, r, h, mat, rot=(0.0, 0.0, 0.0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def _link_plane(name, loc, size, mat):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(mat)
    return obj


def _upgrade_cad_materials(model, dusk=False):
    for path, obj in model.objects.items():
        if obj.type != "MESH" or not obj.data.materials:
            continue
        for idx, slot in enumerate(obj.material_slots):
            mat = slot.material
            if not mat or not mat.node_tree:
                continue
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf is None:
                continue
            pname = path.lower()
            mname = mat.name.lower()
            if "windshield" in pname:
                bsdf.inputs["Base Color"].default_value = (0.90, 0.96, 1.0, 1.0)
                bsdf.inputs["Roughness"].default_value = 0.04
                if "Transmission Weight" in bsdf.inputs:
                    bsdf.inputs["Transmission Weight"].default_value = 0.88
                elif "Transmission" in bsdf.inputs:
                    bsdf.inputs["Transmission"].default_value = 0.88
                if "Alpha" in bsdf.inputs:
                    bsdf.inputs["Alpha"].default_value = 0.35
                bsdf.inputs["IOR"].default_value = 1.52
            elif "tire" in pname or "bump_stop" in pname:
                bsdf.inputs["Roughness"].default_value = 0.85
                bsdf.inputs["Metallic"].default_value = 0.0
                if "Specular IOR Level" in bsdf.inputs:
                    bsdf.inputs["Specular IOR Level"].default_value = 0.25
            elif "powder_coat" in mname or "charcoal" in mname:
                bsdf.inputs["Roughness"].default_value = 0.34
                if "Coat Weight" in bsdf.inputs:
                    bsdf.inputs["Coat Weight"].default_value = 0.28
                    bsdf.inputs["Coat Roughness"].default_value = 0.25

        if dusk and (path.endswith("headlights") or path.endswith("lightbar_lens")):
            mat_copy = obj.active_material.copy()
            obj.material_slots[0].link = "OBJECT"
            obj.material_slots[0].material = mat_copy
            bsdf = next(n for n in mat_copy.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            bsdf.inputs["Base Color"].default_value = (1.0, 0.97, 0.9, 1.0)
            if "Emission Color" in bsdf.inputs:
                bsdf.inputs["Emission Color"].default_value = (1.0, 0.94, 0.82, 1.0)
                bsdf.inputs["Emission Strength"].default_value = 9.0


def _hide_phase2_for_mule(model):
    keep_cab = {
        "cab_floor",
        "mk5_nose_side_l",
        "mk5_nose_side_r",
        "mk5_cowl_brace",
        "mk5_dash_panel",
        "dash_screen",
        "dash_estop_button",
        "steering_wheel",
        "steering_shaft_3_4_dd",
        "steering_ujoint_single",
        "mk5_steering_saddle_top",
        "mk5_steering_saddle_bot",
        "steering_flange_bearings_2x",
        "mk5_pedal_tray",
        "brake_master_and_pedals",
        "front_brake_lines",
        "center_handbrake_lever",
        "mk5_seat_pedestal_0",
        "mk5_seat_pedestal_1",
        "seat_sliders",
        "driver_seat",
        "passenger_seat",
    }
    hide_top_prefixes = (
        "front_hood_mk5_asm",
        "frunk_hood_lid",
        "dump_actuator",
        "dump_bed_base_mk5",
        "schenk_tailgate_mk5",
        "workbench_wall",
        "workbench_arm",
    )
    hide_chassis = ("actuator_base_clevis", "dump_hinge_", "cots_rear_step_hitch")
    for path, obj in model.objects.items():
        if obj.type != "MESH":
            continue
        leaf = path.split("/")[-1]
        in_cab = "/cab_mk5/" in path or path.startswith("cab_mk5/")
        should_hide = False
        if any(p in path for p in hide_top_prefixes):
            should_hide = True
        elif any(h in leaf for h in hide_chassis):
            should_hide = True
        elif in_cab and leaf not in keep_cab:
            should_hide = True
        if should_hide:
            obj.hide_render = True
            obj.hide_viewport = True


def _add_pine_tree(idx, x, y, z0, height, bark_mat, pine_mat):
    _link_cyl(f"trunk_{idx}", (x, y, z0 + height * 0.25), 0.14, height * 0.5, bark_mat, verts=10)
    for tier in range(3):
        frac = 0.42 + tier * 0.22
        r = (0.95 - tier * 0.24) * (height / 6.5)
        bpy.ops.mesh.primitive_cone_add(
            vertices=10,
            radius1=r,
            depth=height * 0.34,
            location=(x, y, z0 + height * frac),
        )
        cone = bpy.context.active_object
        cone.name = f"foliage_{idx}_{tier}"
        cone.data.materials.append(pine_mat)


def _setup_camera(scene, aim_pt, cam_pt, lens=52.0, fstop=5.0, use_dof=True):
    aim = bpy.data.objects.new("aim", None)
    aim.location = Vector(aim_pt)
    camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    camera.data.lens = lens
    camera.data.clip_start = 0.05
    camera.data.clip_end = 250.0
    camera.location = Vector(cam_pt)
    camera.constraints.new("TRACK_TO").target = aim
    if use_dof:
        camera.data.dof.use_dof = True
        camera.data.dof.focus_object = aim
        camera.data.dof.aperture_fstop = fstop
    scene.collection.objects.link(aim)
    scene.collection.objects.link(camera)
    scene.camera = camera
    return camera, aim


def _add_sun(scene, elev_deg, azim_deg, energy, color=(1.0, 0.96, 0.90), angle_deg=1.5):
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy = energy
    sun.data.color = color
    sun.data.angle = math.radians(angle_deg)
    sun.rotation_euler = (
        math.radians(90.0 - elev_deg),
        0.0,
        math.radians(azim_deg),
    )
    scene.collection.objects.link(sun)
    return sun


def _add_area(scene, name, loc, target, energy, size, color=(1.0, 1.0, 1.0)):
    light = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
    light.data.energy = energy
    light.data.size = size
    light.data.color = color
    light.location = Vector(loc)
    light.constraints.new("TRACK_TO").target = target
    scene.collection.objects.link(light)
    return light


def _add_spot(scene, name, loc, dir_vec, energy, spot_deg=48.0, color=(1.0, 0.96, 0.88)):
    light = bpy.data.objects.new(name, bpy.data.lights.new(name, "SPOT"))
    light.data.energy = energy
    light.data.spot_size = math.radians(spot_deg)
    light.data.spot_blend = 0.45
    light.data.color = color
    light.location = Vector(loc)
    tgt = bpy.data.objects.new(f"{name}_tgt", None)
    tgt.location = Vector(loc) + Vector(dir_vec)
    scene.collection.objects.link(tgt)
    light.constraints.new("TRACK_TO").target = tgt
    scene.collection.objects.link(light)
    return light


def _build_scene_01_homestead(scene, model):
    model.play(None)
    z0 = model.box[0].z
    gravel = _make_pbr_mat(
        "gravel",
        (0.24, 0.21, 0.17, 1.0),
        roughness=0.88,
        noise_scale=95.0,
        bump_strength=0.28,
        color2=(0.13, 0.11, 0.09, 1.0),
    )
    grass = _make_pbr_mat(
        "meadow_grass",
        (0.14, 0.19, 0.08, 1.0),
        roughness=0.92,
        noise_scale=45.0,
        bump_strength=0.22,
        color2=(0.24, 0.22, 0.09, 1.0),
    )
    _link_plane("ground_gravel", (0.0, 0.0, z0), 80.0, gravel)
    _link_box("meadow_right", (0.0, -9.2, z0 - 0.015), (70.0, 13.0, 0.04), grass)
    _link_box("meadow_left", (0.0, 9.2, z0 - 0.015), (70.0, 13.0, 0.04), grass)

    # Low split-rail cedar pasture fence behind driveway for clean depth cues (no blocky props)
    cedar = _make_pbr_mat("cedar_fence", (0.28, 0.16, 0.08, 1.0), roughness=0.78, noise_scale=30.0, bump_strength=0.10)
    for px in (-6.0, -3.5, -1.0, 1.5, 4.0):
        _link_box(f"fence_post_{px}", (px, 3.6, z0 + 0.55), (0.14, 0.14, 1.15), cedar)
    _link_box("fence_rail_hi", (-1.0, 3.55, z0 + 0.92), (12.0, 0.06, 0.11), cedar)
    _link_box("fence_rail_lo", (-1.0, 3.55, z0 + 0.52), (12.0, 0.06, 0.11), cedar)

    _set_sky_world(scene, sun_elev_deg=11.0, sun_rot_deg=-135.0, strength=0.65)
    _add_sun(scene, elev_deg=13.0, azim_deg=-125.0, energy=5.0, color=(1.0, 0.86, 0.68), angle_deg=2.2)
    _, aim = _setup_camera(scene, (0.05, 0.0, z0 + 0.78), (4.20, -3.35, z0 + 1.62), lens=50.0, fstop=5.0)
    _add_area(scene, "fill", (2.0, -3.8, z0 + 1.6), aim, energy=95.0, size=2.8, color=(0.82, 0.90, 1.0))
    _add_area(scene, "rim", (-3.2, 2.8, z0 + 2.2), aim, energy=110.0, size=2.2, color=(1.0, 0.85, 0.65))


def _build_scene_02_workbench(scene, model):
    model.play("workbench_setup")
    scene.frame_set(round(3.0 * model.fps))
    z0 = model.box[0].z

    concrete = _make_pbr_mat(
        "driveway_concrete",
        (0.45, 0.44, 0.42, 1.0),
        roughness=0.72,
        noise_scale=32.0,
        bump_strength=0.07,
        color2=(0.37, 0.36, 0.34, 1.0),
    )
    lawn = _make_pbr_mat(
        "lawn",
        (0.11, 0.24, 0.06, 1.0),
        roughness=0.90,
        noise_scale=55.0,
        bump_strength=0.16,
        color2=(0.17, 0.30, 0.08, 1.0),
    )
    deck = _make_pbr_mat("cedar_deck", (0.34, 0.19, 0.09, 1.0), roughness=0.65, noise_scale=35.0, bump_strength=0.07)
    _link_plane("driveway", (0.0, 0.0, z0), 50.0, concrete)
    _link_box("backyard_lawn", (0.0, -6.2, z0 - 0.01), (32.0, 7.5, 0.04), lawn)
    _link_box("wood_deck", (2.2, -3.4, z0 + 0.20), (5.8, 2.4, 0.40), deck)

    # Pine board clamped cleanly onto the open left white HDPE workbench wing (Z ~ 0.683 m, between -0.335 & -1.175 gate arms)
    pine_board = _make_pbr_mat("pine_board", (0.70, 0.50, 0.27, 1.0), roughness=0.55, noise_scale=42.0, bump_strength=0.05)
    clamp_orange = _make_pbr_mat("clamp_orange", (0.88, 0.24, 0.02, 1.0), roughness=0.36)
    steel_bar = _make_pbr_mat("steel_bar", (0.62, 0.64, 0.66, 1.0), roughness=0.25, metallic=0.88)
    _link_box("project_board", (-0.78, 0.72, z0 + 0.703), (0.82, 0.16, 0.036), pine_board, rot=(0, 0, math.radians(2)))
    for cx in (-0.98, -0.58):
        _link_box(f"clamp_bar_{cx}", (cx, 0.805, z0 + 0.665), (0.014, 0.010, 0.24), steel_bar)
        _link_box(f"clamp_jaw_top_{cx}", (cx, 0.77, z0 + 0.733), (0.026, 0.082, 0.022), clamp_orange)
        _link_box(f"clamp_jaw_bot_{cx}", (cx, 0.77, z0 + 0.655), (0.026, 0.082, 0.022), clamp_orange)

    _set_sky_world(scene, sun_elev_deg=30.0, sun_rot_deg=65.0, strength=0.72)
    _add_sun(scene, elev_deg=34.0, azim_deg=55.0, energy=4.8, color=(1.0, 0.95, 0.86), angle_deg=1.8)
    _, aim = _setup_camera(scene, (-0.30, 0.0, z0 + 0.78), (-4.15, 2.95, z0 + 1.82), lens=48.0, fstop=5.6)
    _add_area(scene, "fill", (-2.0, 3.4, z0 + 1.8), aim, energy=80.0, size=2.6, color=(0.86, 0.92, 1.0))


def _build_scene_03_garden_dump(scene, model):
    model.play("dump_cycle")
    scene.frame_set(round(3.5 * model.fps))
    z0 = model.box[0].z

    lawn = _make_pbr_mat(
        "orchard_grass",
        (0.12, 0.23, 0.06, 1.0),
        roughness=0.92,
        noise_scale=50.0,
        bump_strength=0.18,
        color2=(0.19, 0.29, 0.08, 1.0),
    )
    cedar = _make_pbr_mat("cedar_bed", (0.36, 0.20, 0.10, 1.0), roughness=0.72, noise_scale=30.0, bump_strength=0.07)
    mulch = _make_pbr_mat(
        "dark_mulch",
        (0.07, 0.04, 0.025, 1.0),
        roughness=0.95,
        noise_scale=120.0,
        bump_strength=0.45,
        color2=(0.13, 0.08, 0.045, 1.0),
    )
    tarp = _make_pbr_mat("canvas_tarp", (0.60, 0.56, 0.48, 1.0), roughness=0.84, noise_scale=35.0, bump_strength=0.06)

    _link_plane("orchard_ground", (0.0, 0.0, z0), 60.0, lawn)
    for bx, by in ((2.0, -2.8), (-0.3, -3.3), (2.0, -4.6)):
        _link_box(f"garden_bed_{bx}_{by}", (bx, by, z0 + 0.18), (1.8, 0.95, 0.36), cedar)
        _link_box(f"garden_soil_{bx}_{by}", (bx, by, z0 + 0.33), (1.68, 0.83, 0.08), mulch)

    # Canvas drop tarp & organic bumpy mulch mound behind tilted bed
    _link_box("drop_tarp", (-2.15, 0.0, z0 + 0.008), (1.8, 1.7, 0.012), tarp, rot=(0, 0, math.radians(4)))
    for mx, my, mr, mh in ((-2.15, 0.0, 0.42, 0.22), (-1.92, 0.22, 0.30, 0.16), (-2.32, -0.18, 0.32, 0.15)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=mr, location=(mx, my, z0 + mh * 0.25))
        pile = bpy.context.active_object
        pile.name = f"mulch_pile_{mx}"
        pile.scale = (1.15, 1.0, mh / mr)
        pile.data.materials.append(mulch)

    _set_sky_world(scene, sun_elev_deg=26.0, sun_rot_deg=115.0, strength=0.72)
    _add_sun(scene, elev_deg=30.0, azim_deg=105.0, energy=5.0, color=(1.0, 0.96, 0.88), angle_deg=1.6)
    _, aim = _setup_camera(scene, (-0.35, 0.0, z0 + 0.85), (-4.10, 3.15, z0 + 1.72), lens=48.0, fstop=5.6)
    _add_area(scene, "fill", (-1.8, 3.2, z0 + 1.8), aim, energy=85.0, size=2.6, color=(0.86, 0.93, 1.0))


def _build_scene_04_garage_mule(scene, model):
    model.play(None)
    _hide_phase2_for_mule(model)
    z0 = model.box[0].z

    epoxy = _make_pbr_mat(
        "epoxy_floor",
        (0.32, 0.34, 0.36, 1.0),
        roughness=0.20,
        noise_scale=130.0,
        bump_strength=0.02,
        color2=(0.24, 0.25, 0.27, 1.0),
    )
    drywall = _make_pbr_mat("garage_wall", (0.78, 0.77, 0.74, 1.0), roughness=0.82)
    red_cab = _make_pbr_mat("tool_chest_red", (0.58, 0.04, 0.03, 1.0), roughness=0.30, metallic=0.45)
    wood_top = _make_pbr_mat("bench_top", (0.48, 0.32, 0.18, 1.0), roughness=0.55)

    _link_plane("garage_floor", (0.0, 0.0, z0), 26.0, epoxy)
    _link_box("wall_back", (0.0, -3.6, z0 + 1.9), (14.0, 0.2, 3.8), drywall)
    _link_box("wall_side", (-3.8, 0.0, z0 + 1.9), (0.2, 10.0, 3.8), drywall)

    _set_sky_world(scene, strength=0.42, bg_color=(0.78, 0.80, 0.83, 1.0))
    _add_sun(scene, elev_deg=24.0, azim_deg=-35.0, energy=1.8, color=(0.95, 0.97, 1.0), angle_deg=6.0)
    _, aim = _setup_camera(scene, (0.05, 0.0, z0 + 0.58), (3.75, -3.05, z0 + 1.62), lens=46.0, fstop=6.3)
    _add_area(scene, "shop_key_1", (0.8, -1.2, z0 + 2.8), aim, energy=260.0, size=1.8, color=(1.0, 0.98, 0.96))
    _add_area(scene, "shop_key_2", (-0.8, 1.0, z0 + 2.8), aim, energy=200.0, size=1.8, color=(0.96, 0.98, 1.0))
    _add_area(scene, "garage_door_bounce", (4.0, -1.5, z0 + 1.2), aim, energy=150.0, size=2.8, color=(0.90, 0.95, 1.0))


def _build_scene_05_dusk_frunk(scene, model):
    model.play("frunk_check")
    scene.frame_set(round(2.5 * model.fps))
    z0 = model.box[0].z

    dirt = _make_pbr_mat(
        "trail_dirt",
        (0.11, 0.09, 0.07, 1.0),
        roughness=0.90,
        noise_scale=75.0,
        bump_strength=0.28,
        color2=(0.06, 0.05, 0.04, 1.0),
    )
    lake = _make_pbr_mat("lake_water", (0.04, 0.08, 0.14, 1.0), roughness=0.05, metallic=0.1)
    _link_plane("trail_ground", (0.0, 0.0, z0), 50.0, dirt)
    _link_box("misty_lake", (-6.0, 8.5, z0 - 0.03), (40.0, 14.0, 0.03), lake)

    _set_sky_world(scene, strength=0.48, bg_color=(0.09, 0.16, 0.30, 1.0))
    _add_sun(scene, elev_deg=8.0, azim_deg=-155.0, energy=1.1, color=(0.55, 0.72, 1.0), angle_deg=6.0)
    _, aim = _setup_camera(scene, (0.08, 0.0, z0 + 0.80), (4.15, -3.25, z0 + 1.65), lens=48.0, fstop=5.0)
    _add_area(scene, "twilight_fill", (2.6, -3.2, z0 + 1.7), aim, energy=120.0, size=2.8, color=(0.65, 0.80, 1.0))

    # Forward beams from twin 4" LED headlights & 20" roof lightbar
    _add_spot(scene, "hl_left_beam", (1.30, 0.32, z0 + 0.65), (1.0, 0.04, -0.14), energy=360.0, spot_deg=44.0)
    _add_spot(scene, "hl_right_beam", (1.30, -0.32, z0 + 0.65), (1.0, -0.04, -0.14), energy=360.0, spot_deg=44.0)
    _add_spot(scene, "lightbar_beam", (0.43, 0.0, z0 + 1.70), (1.0, 0.0, -0.22), energy=520.0, spot_deg=55.0)

    # Compact warm lantern nestled inside open passenger-offset Husky tote + subtle coil rope torus
    lantern_mat = _make_pbr_mat("lantern_glow", (1.0, 0.82, 0.45, 1.0), roughness=0.2)
    l_bsdf = next(n for n in lantern_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    if "Emission Color" in l_bsdf.inputs:
        l_bsdf.inputs["Emission Color"].default_value = (1.0, 0.74, 0.32, 1.0)
        l_bsdf.inputs["Emission Strength"].default_value = 4.2
    dark_cap = _make_pbr_mat("lantern_cap", (0.08, 0.08, 0.09, 1.0), roughness=0.45)
    rope_mat = _make_pbr_mat("hemp_rope", (0.48, 0.36, 0.21, 1.0), roughness=0.9, noise_scale=80.0, bump_strength=0.2)
    _link_cyl("camp_lantern", (1.05, -0.13, z0 + 0.566), 0.038, 0.11, lantern_mat, verts=16)
    _link_cyl("camp_lantern_cap", (1.05, -0.13, z0 + 0.631), 0.042, 0.02, dark_cap, verts=16)
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=0.070, minor_radius=0.012, location=(1.01, 0.05, z0 + 0.523 + k * 0.02)
        )
        r = bpy.context.active_object
        r.name = f"rope_coil_{k}"
        r.data.materials.append(rope_mat)

    pt = bpy.data.objects.new("lantern_pt", bpy.data.lights.new("lantern_pt", "POINT"))
    pt.data.energy = 26.0
    pt.data.color = (1.0, 0.76, 0.38)
    pt.data.shadow_soft_size = 0.08
    pt.location = (1.04, -0.06, z0 + 0.72)
    scene.collection.objects.link(pt)

    # Soft subtle compositor glare for LEDs without washing out grille
    try:
        scene.use_nodes = True
        tree = bpy.data.node_groups.new("glare", "CompositorNodeTree")
        scene.compositing_node_group = tree
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        layers = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        glare.inputs["Type"].default_value = "Bloom"
        if "Threshold" in glare.inputs:
            glare.inputs["Threshold"].default_value = 3.5
        if "Mix" in glare.inputs:
            glare.inputs["Mix"].default_value = -0.65
        out_n = tree.nodes.new("NodeGroupOutput")
        tree.links.new(layers.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], out_n.inputs[0])
    except Exception as exc:
        print(f"Bloom compositor skipped: {exc}")


SCENES = {
    "scene_01_homestead_hero": (_build_scene_01_homestead, False),
    "scene_02_backyard_workbench": (_build_scene_02_workbench, False),
    "scene_03_garden_dump": (_build_scene_03_garden_dump, False),
    "scene_04_garage_build": (_build_scene_04_garage_mule, False),
    "scene_05_dusk_trail_frunk": (_build_scene_05_dusk_frunk, True),
}


def configure_renderer(scene, final: bool):
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast" if final else "None"
    if final:
        scene.render.resolution_x, scene.render.resolution_y = 1600, 1000
        scene.render.engine = "CYCLES"
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "METAL", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                break
        for d in prefs.devices:
            d.use = d.type != "CPU"
        scene.cycles.device = "GPU" if any(d.use for d in prefs.devices) else "CPU"
        scene.cycles.samples = 96
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = 0.02
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        print(f"CYCLES_DEVICE={scene.cycles.device} devices={[ (d.name, d.type, d.use) for d in prefs.devices ]}")
    else:
        scene.render.resolution_x, scene.render.resolution_y = 1280, 800
        scene.render.engine = "BLENDER_EEVEE"


def main():
    args = sys.argv[1:]
    if not args or args[0] not in SCENES:
        raise SystemExit(f"Usage: cad run render_brochure_blender.py <{'|'.join(SCENES)}> [--final]")
    shot_name = args[0]
    final = "--final" in args[1:]

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    model = load(GLB_PATH, fps=24)

    builder, dusk = SCENES[shot_name]
    _upgrade_cad_materials(model, dusk=dusk)
    builder(scene, model)
    configure_renderer(scene, final=final)

    suffix = ".png" if final else "_draft.png"
    out_path = OUT_DIR / f"{shot_name}{suffix}"
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"WROTE {out_path}")


if __name__ == "__main__":
    main()
