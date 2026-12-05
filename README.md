# Swift Loop 1.1.1

Insert native loop cuts and automatically apply EdgeFlow Set Flow after confirmation.

## Requirements

- Blender 4.5 LTS through 5.3.x (target compatibility; interactive testing required).
- No separately installed extension is required. EdgeFlow is bundled; NumPy is supplied by Blender.

## Installation and use

Remove any development version, restart Blender, then install this ZIP through Preferences > Get Extensions > Install from Disk. In single-object mesh Edit Mode, click and hold the Loop Cut icon in the left toolbar and select Swift Loop from its flyout. Swift Loop has a distinct turquoise curved-ring icon. Hover to preview, click/drag and release to insert a native loop. Set Flow runs after the native operation finishes. The number of cuts and Correct UV options are in the tool settings. Ctrl+Shift+R is also available. Ctrl+R remains unchanged.

## Notes

The preview is the native linear preview, not a curvature-corrected preview. Flow is skipped if topology or selection checks fail, the operation times out, or the edit context changes. Undo may take two steps. Warnings are printed to the system console with the prefix [Swift Loop]. No network or filesystem permissions are required.

## Credits and license

Maintainer: Peter Gatchev. EdgeFlow by Benjamin Sauder and contributors is bundled and adapted from https://github.com/BenjaminSauder/EdgeFlow/ (commit 9d8f6918f26b33c8627f51af7f38cd26a44802d8). Original license and documentation are in edgeflow/. Changes: unique operator and menu IDs, integrated registration and preferences. Swift Loop is licensed GPL-3.0-or-later. See LICENSE.txt.

## Built-in mesh tools

Set Flow, Set Curve and Set Linear are available in the Edge menu; Set Vertex Curve is available in the Vertex menu. The optional right-click submenu is controlled in Swift Loop preferences.
