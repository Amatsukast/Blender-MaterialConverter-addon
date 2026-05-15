# Material Converter

A Blender addon that solves the base color shift problem when importing FBX assets from Unity, and provides batch adjustment of Principled BSDF parameters across multiple objects and materials.

- Blender 4.2+
- Version 1.3.4

---

## The Problem

When you export an FBX from Unity and import it into Blender, the base color of your materials becomes noticeably lighter. This happens due to a mismatch in how Unity and Blender interpret color space (sRGB vs. Linear).

|                                     | Color (Hex) |
| ----------------------------------- | ----------- |
| Unity (original)                    | `#345BB4`   |
| Blender after import (shifted)      | `#7DA1DB`   |
| Blender after conversion (restored) | `#345BB4`   |

The screenshots below show the color picker values at each stage:

<table>
  <tr>
    <th>Unity (original)<br><code>#345BB4</code></th>
    <th>Blender after import (shifted)<br><code>#7DA1DB</code></th>
    <th>Blender after conversion (restored)<br><code>#345BB4</code></th>
  </tr>
  <tr>
    <td><img src="images/color_unity.webp" alt="Unity color picker showing #345BB4"></td>
    <td><img src="images/color_blender_before.webp" alt="Blender color picker showing #7DA1DB"></td>
    <td><img src="images/color_blender_after.webp" alt="Blender color picker showing #345BB4 after correction"></td>
  </tr>
</table>

---

## Features

### Auto Base Color Conversion

Corrects the color shift caused by the Unity-to-Blender color space mismatch with a single click. The conversion follows the path:

```
Linear → HEX (integer, no gamma) → sRGB → Linear (IEC 61966-2-1)
```

- Only processes materials that have not already been converted (tracked via a `converted_by_mytool` flag)
- Double-conversion is prevented automatically
- Fully undoable via Ctrl+Z

### Batch Parameter Adjustment

Apply Principled BSDF parameters to all selected objects at once. Each parameter has an individual checkbox to include or exclude it from the batch operation. You can also apply a single parameter immediately using the checkmark button on each row.

Supported parameters:

- Base Color
- Metallic
- Roughness
- IOR
- Alpha
- Specular (IOR Level)
- Transmission Weight
- Emission Color
- Emission Strength
- Subsurface Weight
- Subsurface Scale
- Subsurface Radius

### Converted Materials List

A dedicated panel lists all materials that have been processed by the conversion. You can reset individual materials or clear all flags at once, allowing reconversion when needed.

---

## UI Overview

The addon adds a "Material Converter" tab to the 3D Viewport sidebar (N key).

<img src="images/blender_ui.webp" alt="Material Converter UI panels" width="35%">

The sidebar contains three panels in order:

1. **Material Converter** — Batch parameter adjustment with per-row apply buttons
2. **Auto Base Color Conversion** — Single button to run the color space correction
3. **Converted Materials List** — View and reset conversion flags per material

---

## Installation

1. Download the latest release zip from the [Releases](../../releases) page.
   - File name: `Material_Converter_addon-v1_3_4.zip`
2. Open Blender and go to **Edit > Preferences > Add-ons**.
3. Click **Install...** and select the downloaded zip file.
4. Enable the addon by checking the checkbox next to **Material Converter**.

---

## Usage

**Auto Base Color Conversion (recommended first step after FBX import):**

1. Select the objects whose materials you want to correct.
2. Open the sidebar (N key) and go to the **Material Converter** tab.
3. In the **Auto Base Color Conversion** panel, click **Run Color Conversion**.

**Batch parameter adjustment:**

1. Select one or more objects.
2. In the **Material Converter** panel, check the parameters you want to apply and set their values.
3. Click **Apply All** to apply all checked parameters at once, or use the checkmark button on a single row to apply just that one parameter.
4. Use **Reset to Defaults** to restore all slider values to Blender's defaults without affecting the materials.

**Managing converted materials:**

- The **Converted Materials List** panel shows which materials have been processed.
- Click the X button next to a material name to reset its flag (allows reconversion).
- Click **Reset All** to clear all flags at once.

---

## How the Color Conversion Works

The root cause is that Unity stores colors in sRGB space, but Blender's Principled BSDF expects linear values. When Blender reads the FBX, it interprets the raw float values directly without applying the correct gamma curve, resulting in a washed-out color.

This addon corrects it by reversing the process:

1. **Read** the current Base Color linear value from the Principled BSDF node.
2. **Convert to integer** by multiplying by 255 and rounding (no gamma applied — this mirrors what Unity stores as a HEX value).
3. **Normalize back** to the 0.0–1.0 range as sRGB values.
4. **Apply sRGB-to-Linear conversion** using the IEC 61966-2-1 standard formula:
   - If `c < 0.04045`: `linear = c / 12.92`
   - Otherwise: `linear = ((c + 0.055) / 1.055) ** 2.4`
5. **Write** the corrected linear value back to the Base Color input and mark the material as converted.

---

## FAQ

**Q: What if the color looks wrong after conversion?**
A: Reset the material flag from the Converted Materials List panel, then run the conversion again.

**Q: Can I adjust parameters other than Base Color in batch?**
A: Yes. The Material Converter panel supports all major Principled BSDF parameters.

**Q: Does it work with many materials at once?**
A: Yes. It processes all material slots on all selected objects in a single operation.

**Q: Is it undoable?**
A: Yes. All operations are registered as standard Blender operators and support Ctrl+Z.

**Q: What Blender version is required?**
A: Blender 4.2 or later.

---

## License

This addon is distributed under the [GNU General Public License v3.0](LICENSE).
