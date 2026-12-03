# Swift Loop 1.0.0

Insert native loop cuts and automatically apply EdgeFlow Set Flow after confirmation.

## Requirements

- Blender 5.3 or newer (development build tested by the maintainer on 5.3).
- [EdgeFlow](https://extensions.blender.org/add-ons/edgeflow/) installed and enabled separately.

## Installation and use

Remove any development version, restart Blender, then install this ZIP through Preferences > Get Extensions > Install from Disk. In single-object mesh Edit Mode, click and hold the Loop Cut icon in the left toolbar and select Swift Loop from its flyout. Swift Loop has a distinct turquoise curved-ring icon. Hover to preview, click/drag and release to insert a native loop. Set Flow runs after the native operation finishes. The number of cuts and Correct UV options are in the tool settings. Ctrl+Shift+R is also available. Ctrl+R remains unchanged.

## Notes

The preview is the native linear preview, not a curvature-corrected preview. Flow is skipped if topology or selection checks fail, the operation times out, or the edit context changes. Undo may take two steps. Warnings are printed to the system console with the prefix [Swift Loop]. No network or filesystem permissions are required.

## Credits and license

Maintainer: Peter Gatchev. EdgeFlow by Benjamin Sauder and contributors is a separate dependency; its source is not bundled. Swift Loop is licensed GPL-3.0-or-later. See LICENSE.txt.
