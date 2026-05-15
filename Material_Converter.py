import bpy


class MATERIALCONVERTER_OT_reset_converted_flag(bpy.types.Operator):
    bl_idname = "material.reset_converted_flag"
    bl_label = "Individual Reset"
    mat_name: bpy.props.StringProperty()

    def execute(self, context):
        mat = bpy.data.materials.get(self.mat_name)
        if mat and "converted_by_mytool" in mat:
            del mat["converted_by_mytool"]
        return {"FINISHED"}


class MATERIALCONVERTER_OT_reset_all_converted_flags(bpy.types.Operator):
    bl_idname = "material.reset_all_converted_flags"
    bl_label = "Reset All"

    def execute(self, context):
        for mat in bpy.data.materials:
            if "converted_by_mytool" in mat:
                del mat["converted_by_mytool"]
        return {"FINISHED"}


# Property group for the addon
class MaterialConverterProperties(bpy.types.PropertyGroup):
    # Checkboxes for each parameter
    use_base_color: bpy.props.BoolProperty(
        name="", description="Apply Base Color in batch", default=False
    )
    use_metallic: bpy.props.BoolProperty(
        name="", description="Apply Metallic in batch", default=True
    )
    use_roughness: bpy.props.BoolProperty(
        name="", description="Apply Roughness in batch", default=True
    )
    use_ior: bpy.props.BoolProperty(
        name="", description="Apply IOR in batch", default=True
    )
    use_alpha: bpy.props.BoolProperty(
        name="", description="Apply Alpha in batch", default=True
    )
    use_specular: bpy.props.BoolProperty(
        name="", description="Apply Specular in batch", default=True
    )
    use_transmission: bpy.props.BoolProperty(
        name="", description="Apply Transmission in batch", default=True
    )
    use_emission_color: bpy.props.BoolProperty(
        name="", description="Apply Emission Color in batch", default=False
    )
    use_emission_strength: bpy.props.BoolProperty(
        name="", description="Apply Emission Strength in batch", default=False
    )
    use_subsurface: bpy.props.BoolProperty(
        name="", description="Apply Subsurface Weight in batch", default=False
    )
    use_subsurface_scale: bpy.props.BoolProperty(
        name="", description="Apply Subsurface Scale in batch", default=False
    )
    use_subsurface_radius: bpy.props.BoolProperty(
        name="", description="Apply Subsurface Radius in batch", default=False
    )

    # Values for each parameter (Blender defaults)
    base_color: bpy.props.FloatVectorProperty(
        name="Base Color",
        subtype="COLOR",
        default=(0.8, 0.8, 0.8),
        min=0.0,
        max=1.0,
        description="Base Color",
    )
    metallic: bpy.props.FloatProperty(
        name="Metallic", default=0.0, min=0.0, max=1.0, description="Metallic"
    )
    roughness: bpy.props.FloatProperty(
        name="Roughness", default=0.5, min=0.0, max=1.0, description="Roughness"
    )
    ior: bpy.props.FloatProperty(
        name="IOR", default=1.5, min=1.0, max=3.0, description="IOR"
    )
    alpha: bpy.props.FloatProperty(
        name="Alpha", default=1.0, min=0.0, max=1.0, description="Alpha"
    )
    specular: bpy.props.FloatProperty(
        name="Specular",
        default=0.5,
        min=0.0,
        max=1.0,
        description="Specular (IOR Level)",
    )
    transmission: bpy.props.FloatProperty(
        name="Transmission",
        default=0.0,
        min=0.0,
        max=1.0,
        description="Transmission (Weight)",
    )
    emission_color: bpy.props.FloatVectorProperty(
        name="Emission Color",
        subtype="COLOR",
        default=(1.0, 1.0, 1.0, 1.0),
        min=0.0,
        max=1.0,
        size=4,
        description="Emission Color",
    )
    emission_strength: bpy.props.FloatProperty(
        name="Emission Strength", default=0.0, min=0.0, description="Emission Strength"
    )
    subsurface: bpy.props.FloatProperty(
        name="Subsurface Weight",
        default=0.0,
        min=0.0,
        max=1.0,
        description="Subsurface Weight",
    )
    subsurface_scale: bpy.props.FloatProperty(
        name="Subsurface Scale",
        default=0.05,
        min=0.0,
        max=10.0,
        description="Subsurface Scale",
    )
    subsurface_radius: bpy.props.FloatVectorProperty(
        name="Subsurface Radius",
        subtype="COLOR",
        default=(1.0, 0.2, 0.1),
        min=0.0,
        max=1.0,
        size=3,
        description="Subsurface Radius (RGB)",
    )


# Batch Apply Operator
class MATERIALCONVERTER_OT_batch_principled_adjust(bpy.types.Operator):
    """Apply checked parameters to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.batch_principled_adjust"
    bl_label = "Apply All"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            # チェックされたものだけ反映
                            if props.use_base_color:
                                node.inputs["Base Color"].default_value = (
                                    *props.base_color,
                                    1.0,
                                )
                            if props.use_metallic:
                                node.inputs["Metallic"].default_value = props.metallic
                            if props.use_roughness:
                                node.inputs["Roughness"].default_value = props.roughness
                            if props.use_ior:
                                node.inputs["IOR"].default_value = props.ior
                            if props.use_alpha:
                                node.inputs["Alpha"].default_value = props.alpha
                            if props.use_specular:
                                node.inputs["Specular IOR Level"].default_value = (
                                    props.specular
                                )
                            if props.use_transmission:
                                node.inputs["Transmission Weight"].default_value = (
                                    props.transmission
                                )
                            if props.use_emission_color:
                                node.inputs["Emission Color"].default_value = (
                                    *props.emission_color,
                                    1.0,
                                )
                            if props.use_emission_strength:
                                node.inputs["Emission Strength"].default_value = (
                                    props.emission_strength
                                )
                            if props.use_subsurface:
                                node.inputs["Subsurface Weight"].default_value = (
                                    props.subsurface
                                )
                            if props.use_subsurface_scale:
                                node.inputs["Subsurface Scale"].default_value = (
                                    props.subsurface_scale
                                )
                            if props.use_subsurface_radius:
                                node.inputs["Subsurface Radius"].default_value = (
                                    props.subsurface_radius
                                )
        return {"FINISHED"}


# Individual Parameter Apply Operators
class MATERIALCONVERTER_OT_apply_base_color(bpy.types.Operator):
    """Apply only Base Color to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_base_color"
    bl_label = "Apply Base Color"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Base Color"].default_value = (
                                *props.base_color,
                                1.0,
                            )
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_metallic(bpy.types.Operator):
    """Apply only Metallic to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_metallic"
    bl_label = "Apply Metallic"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Metallic"].default_value = props.metallic
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_roughness(bpy.types.Operator):
    """Apply only Roughness to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_roughness"
    bl_label = "Apply Roughness"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Roughness"].default_value = props.roughness
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_ior(bpy.types.Operator):
    """Apply only IOR to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_ior"
    bl_label = "Apply IOR"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["IOR"].default_value = props.ior
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_alpha(bpy.types.Operator):
    """Apply only Alpha to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_alpha"
    bl_label = "Apply Alpha"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Alpha"].default_value = props.alpha
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_specular(bpy.types.Operator):
    """Apply only Specular to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_specular"
    bl_label = "Apply Specular"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Specular IOR Level"].default_value = (
                                props.specular
                            )
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_transmission(bpy.types.Operator):
    """Apply only Transmission to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_transmission"
    bl_label = "Apply Transmission"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Transmission Weight"].default_value = (
                                props.transmission
                            )
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_emission_color(bpy.types.Operator):
    """Apply only Emission Color to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_emission_color"
    bl_label = "Apply Emission Color"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Emission Color"].default_value = (
                                *props.emission_color,
                                1.0,
                            )
        return {"FINISHED"}


class MATERIALCONVERTER_OT_apply_emission_strength(bpy.types.Operator):
    """Apply only Emission Strength to all selected objects' Principled BSDF nodes"""

    bl_idname = "material.apply_emission_strength"
    bl_label = "Apply Emission Strength"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            node.inputs["Emission Strength"].default_value = (
                                props.emission_strength
                            )
        return {"FINISHED"}


class MATERIALCONVERTER_OT_reset_defaults(bpy.types.Operator):
    """Reset all parameters to Blender's default values"""

    bl_idname = "material.reset_principled_defaults"
    bl_label = "Reset to Defaults"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        props = context.scene.material_converter_props
        props.base_color = (0.8, 0.8, 0.8)
        props.metallic = 0.0
        props.roughness = 0.5
        props.ior = 1.5
        props.alpha = 1.0
        props.specular = 0.5
        props.transmission = 0.0
        props.emission_color = (1.0, 1.0, 1.0, 1.0)
        props.emission_strength = 0.0
        props.subsurface = 0.0
        props.subsurface_scale = 0.05
        props.subsurface_radius = (1.0, 0.2, 0.1)
        return {"FINISHED"}


class MATERIALCONVERTER_OT_basecolor_hex_apply(bpy.types.Operator):
    """Convert Base Color of all materials in selected objects from
    Linear -> HEX (no gamma) -> sRGB -> Linear and re-apply"""

    bl_idname = "material.basecolor_hex_apply"
    bl_label = "Run Color Conversion"
    bl_options = {"REGISTER", "UNDO"}

    def srgb_to_linear(self, c):
        if c < 0.04045:
            return c / 12.92
        else:
            return ((c + 0.055) / 1.055) ** 2.4

    def execute(self, context):
        for obj in context.selected_objects:
            if not hasattr(obj, "material_slots"):
                continue
            for slot in obj.material_slots:
                mat = slot.material
                if mat and mat.use_nodes:
                    # 1. Check flag. Skip if already converted.
                    if mat.get("converted_by_mytool", False):
                        continue
                    for node in mat.node_tree.nodes:
                        if node.type == "BSDF_PRINCIPLED":
                            # 1. Get Base Color (Linear)
                            rgb = node.inputs["Base Color"].default_value[:3]
                            # 2. Multiply Linear value by 255 and round to int (HEX conversion without gamma)
                            int_rgb = [int(v * 255 + 0.5) for v in rgb]
                            # 3. HEX -> sRGB (0-1)
                            r = int_rgb[0] / 255.0
                            g = int_rgb[1] / 255.0
                            b = int_rgb[2] / 255.0
                            # 4. sRGB -> Linear
                            r_lin = self.srgb_to_linear(r)
                            g_lin = self.srgb_to_linear(g)
                            b_lin = self.srgb_to_linear(b)
                            node.inputs["Base Color"].default_value = (
                                r_lin,
                                g_lin,
                                b_lin,
                                1.0,
                            )
                    # 2. Save converted flag here
                    mat["converted_by_mytool"] = True
        self.report(
            {"INFO"},
            "Base Color converted via HEX (no gamma) → sRGB → Linear and reapplied",
        )
        return {"FINISHED"}


# UI Panels
class MATERIALCONVERTER_PT_batch_principled_panel(bpy.types.Panel):
    bl_label = "Material Converter"
    bl_idname = "MATERIALCONVERTER_PT_batch_principled_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Material Converter"
    bl_order = 0

    def draw(self, context):
        layout = self.layout
        props = context.scene.material_converter_props

        layout.operator("material.reset_principled_defaults", icon="LOOP_BACK")

        row = layout.row(align=True)
        row.prop(props, "use_base_color", text="")
        row.prop(props, "base_color")
        row.operator("material.apply_base_color", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_metallic", text="")
        row.prop(props, "metallic")
        row.operator("material.apply_metallic", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_roughness", text="")
        row.prop(props, "roughness")
        row.operator("material.apply_roughness", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_ior", text="")
        row.prop(props, "ior")
        row.operator("material.apply_ior", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_alpha", text="")
        row.prop(props, "alpha")
        row.operator("material.apply_alpha", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_subsurface", text="")
        row.prop(props, "subsurface")

        row = layout.row(align=True)
        row.prop(props, "use_subsurface_radius", text="")
        row.prop(props, "subsurface_radius")

        row = layout.row(align=True)
        row.prop(props, "use_subsurface_scale", text="")
        row.prop(props, "subsurface_scale")

        row = layout.row(align=True)
        row.prop(props, "use_specular", text="")
        row.prop(props, "specular")
        row.operator("material.apply_specular", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_transmission", text="")
        row.prop(props, "transmission")
        row.operator("material.apply_transmission", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_emission_color", text="")
        row.prop(props, "emission_color")
        row.operator("material.apply_emission_color", text="", icon="CHECKMARK")

        row = layout.row(align=True)
        row.prop(props, "use_emission_strength", text="")
        row.prop(props, "emission_strength")
        row.operator("material.apply_emission_strength", text="", icon="CHECKMARK")

        layout.separator()
        layout.operator("material.batch_principled_adjust", icon="CHECKMARK")


class MATERIALCONVERTER_PT_convert_materials_panel(bpy.types.Panel):
    bl_label = "Auto Base Color Conversion"
    bl_idname = "MATERIALCONVERTER_PT_convert_materials_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Material Converter"
    bl_order = 1

    def draw(self, context):
        layout = self.layout
        layout.operator("material.basecolor_hex_apply", icon="COLOR")


class MATERIALCONVERTER_PT_converted_materials_panel(bpy.types.Panel):
    bl_label = "Converted Materials List"
    bl_idname = "MATERIALCONVERTER_PT_converted_materials_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Material Converter"
    bl_order = 2

    def draw(self, context):
        layout = self.layout
        layout.operator(
            "material.reset_all_converted_flags", icon="TRASH", text="Reset All"
        )
        converted_mats = [
            m for m in bpy.data.materials if m.get("converted_by_mytool", False)
        ]
        if converted_mats:
            for mat in converted_mats:
                row = layout.row(align=True)
                row.label(text=mat.name, icon="CHECKMARK")
                op = row.operator("material.reset_converted_flag", text="", icon="X")
                op.mat_name = mat.name
        else:
            layout.label(text="No converted materials.")


# Register / Unregister
classes = (
    MATERIALCONVERTER_OT_reset_converted_flag,
    MATERIALCONVERTER_OT_reset_all_converted_flags,
    MaterialConverterProperties,
    MATERIALCONVERTER_OT_batch_principled_adjust,
    MATERIALCONVERTER_OT_apply_base_color,
    MATERIALCONVERTER_OT_apply_metallic,
    MATERIALCONVERTER_OT_apply_roughness,
    MATERIALCONVERTER_OT_apply_ior,
    MATERIALCONVERTER_OT_apply_alpha,
    MATERIALCONVERTER_OT_apply_specular,
    MATERIALCONVERTER_OT_apply_transmission,
    MATERIALCONVERTER_OT_apply_emission_color,
    MATERIALCONVERTER_OT_apply_emission_strength,
    MATERIALCONVERTER_OT_reset_defaults,
    MATERIALCONVERTER_OT_basecolor_hex_apply,
    MATERIALCONVERTER_PT_batch_principled_panel,
    MATERIALCONVERTER_PT_convert_materials_panel,
    MATERIALCONVERTER_PT_converted_materials_panel,
)


def register():
    # Register all classes in the tuple
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.material_converter_props = bpy.props.PointerProperty(
        type=MaterialConverterProperties
    )


def unregister():
    # Unregister all classes in reverse order
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
    del bpy.types.Scene.material_converter_props
