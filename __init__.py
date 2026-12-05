# SPDX-License-Identifier: GPL-3.0-or-later
"""Native Loop Cut with bundled EdgeFlow geometry operators."""
import time
from pathlib import Path

import bpy
import bmesh

from . import edgeflow

_keymaps = []
_sessions = {}
_enabled = False


def flow_available():
    try:
        bpy.ops.mesh.swift_loop_set_edge_flow.get_rna_type()
        return True
    except (AttributeError, RuntimeError, KeyError):
        return False


class MESH_OT_swift_loop(bpy.types.Operator):
    bl_idname = 'mesh.swift_loop'
    bl_label = 'Swift Loop'
    bl_description = 'Insert a native loop cut, then apply EdgeFlow Set Flow'

    @classmethod
    def poll(cls, context):
        return (context.mode == 'EDIT_MESH' and context.area is not None
                and context.area.type == 'VIEW_3D' and context.region is not None
                and context.region.type == 'WINDOW'
                and len(context.objects_in_mode) == 1)

    def invoke(self, context, event):
        if not flow_available():
            self.report({'ERROR'}, 'Internal Swift Loop flow operator is unavailable')
            return {'CANCELLED'}
        window = context.window
        key = window.as_pointer()
        if key in _sessions:
            self.report({'WARNING'}, 'Previous loop cut is still pending')
            return {'CANCELLED'}
        obj = context.edit_object
        count = len(bmesh.from_edit_mesh(obj.data).verts)
        area, region = context.area, context.region
        existing = {op.as_pointer() for op in window.modal_operators}
        tool = context.workspace.tools.from_space_view3d_mode('EDIT_MESH', create=False)
        toolbar = bool(tool and tool.idname == 'swift_loop.loop_cut' and event.type == 'LEFTMOUSE')
        try:
            if toolbar:
                props = tool.operator_properties('mesh.loopcut_slide')
                result = bpy.ops.mesh.loopcut_slide(
                    'INVOKE_DEFAULT',
                    MESH_OT_loopcut={'number_cuts': props.MESH_OT_loopcut.number_cuts},
                    TRANSFORM_OT_edge_slide={'release_confirm': True,
                                             'correct_uv': props.TRANSFORM_OT_edge_slide.correct_uv})
            else:
                result = bpy.ops.mesh.loopcut_slide('INVOKE_DEFAULT')
        except (RuntimeError, ReferenceError, AttributeError, ValueError) as exc:
            self.report({'ERROR'}, str(exc))
            return {'CANCELLED'}
        if 'CANCELLED' in result:
            return {'CANCELLED'}
        started = time.monotonic()
        idle = 0

        def tick():
            nonlocal idle
            try:
                if not _enabled or time.monotonic() - started > 120:
                    if _enabled:
                        print("[Swift Loop] Flow monitor timed out")
                    return None
                if window not in bpy.context.window_manager.windows[:]:
                    return None
                if area not in window.screen.areas[:] or region not in area.regions[:]:
                    return None
                if obj.mode != 'EDIT' or window.view_layer.objects.active != obj:
                    return None
                active = [op for op in window.modal_operators
                          if op.as_pointer() not in existing
                          and any(name in op.bl_idname.lower() for name in ("loopcut", "edge_slide"))]
                if active:
                    idle = 0
                    return 0.1
                idle += 1
                if idle < 2:
                    return 0.1
                # Run once, outside the wrapper and native modal event handlers.
                with bpy.context.temp_override(window=window, area=area, region=region):
                    if bpy.context.mode != 'EDIT_MESH' or len(bpy.context.objects_in_mode) != 1:
                        print("[Swift Loop] Edit context changed; flow skipped")
                        return None
                    current = bmesh.from_edit_mesh(obj.data)
                    added = len(current.verts) - count
                    if added <= 0:
                        return None
                    # Native Loop Cut selects the inserted ring. Avoid relying on
                    # BMesh element identities across a native modal operation.
                    selected = [e for e in current.edges if e.select and not e.hide]
                    selected_verts = {v for e in selected for v in e.verts}
                    if not selected or len(selected_verts) > added:
                        print(f'[Swift Loop] Flow skipped: added={added}, selected vertices={len(selected_verts)}, selected edges={len(selected)}')
                        return None
                    if not flow_available() or not bpy.ops.mesh.swift_loop_set_edge_flow.poll():
                        print('[Swift Loop] Internal flow operator unavailable in this context')
                        return None
                    result = bpy.ops.mesh.swift_loop_set_edge_flow('INVOKE_DEFAULT')
                    if 'CANCELLED' in result:
                        print('[Swift Loop] Set Flow was cancelled')
                return None
            except Exception as exc:
                print('[Swift Loop] Deferred flow stopped:', exc)
                return None

        def callback():
            delay = None
            try:
                delay = tick()
                return delay
            finally:
                if delay is None:
                    _sessions.pop(key, None)

        _sessions[key] = callback
        try:
            bpy.app.timers.register(callback, first_interval=0.1)
        except Exception as exc:
            _sessions.pop(key, None)
            self.report({'WARNING'}, f'Loop started; flow monitor unavailable: {exc}')
        return {'FINISHED'}


class MESH_WST_swift_loop(bpy.types.WorkSpaceTool):
    bl_space_type = 'VIEW_3D'
    bl_context_mode = 'EDIT_MESH'
    bl_idname = 'swift_loop.loop_cut'
    bl_label = 'Swift Loop'
    bl_description = 'Native Loop Cut followed by EdgeFlow Set Flow'
    bl_icon = str(Path(__file__).resolve().parent / 'icons' / 'swift_loop')
    bl_widget = 'VIEW3D_GGT_mesh_preselect_edgering'
    bl_operator = 'mesh.loopcut_slide'

    @staticmethod
    def draw_settings(context, layout, tool):
        props = tool.operator_properties('mesh.loopcut_slide')
        layout.prop(props.MESH_OT_loopcut, 'number_cuts')
        layout.prop(props.TRANSFORM_OT_edge_slide, 'correct_uv')
    bl_keymap = (('mesh.swift_loop', {'type': 'LEFTMOUSE', 'value': 'PRESS'}, None),)


def draw_menu(self, context):
    self.layout.operator('mesh.swift_loop')


def register():
    global _enabled
    edgeflow.register()
    bpy.utils.register_class(MESH_OT_swift_loop)
    # Join the native Loop Cut flyout without introducing a separator.
    bpy.utils.register_tool(MESH_WST_swift_loop, after={"builtin.loop_cut"}, separator=False, group=False)
    bpy.types.VIEW3D_MT_edit_mesh_edges.append(draw_menu)
    kc = bpy.context.window_manager.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name='Mesh', space_type='EMPTY')
        kmi = km.keymap_items.new('mesh.swift_loop', 'R', 'PRESS', ctrl=True, shift=True)
        _keymaps.append((km, kmi))
    _enabled = True


def unregister():
    global _enabled
    _enabled = False
    for callback in list(_sessions.values()):
        if bpy.app.timers.is_registered(callback):
            bpy.app.timers.unregister(callback)
    _sessions.clear()
    for km, kmi in _keymaps:
        km.keymap_items.remove(kmi)
    _keymaps.clear()
    bpy.types.VIEW3D_MT_edit_mesh_edges.remove(draw_menu)
    bpy.utils.unregister_tool(MESH_WST_swift_loop)
    bpy.utils.unregister_class(MESH_OT_swift_loop)
    edgeflow.unregister()
