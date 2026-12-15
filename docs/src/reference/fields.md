# Explore a thermal field in 3D

[Open the thermal plume in Studio](https://charlot-lang.dev/studio/?example=thermal). A 6 m × 4 m × 3 m enclosure contains 5,525 samples. Each has a temperature in kelvins and three velocity components in metres per second. This is a synthetic field for checking visualization and units. It has no measured boundary conditions or fluid solver.

## Follow one location through four views

1. In **Volume**, click the bright core. Studio integrates color and opacity through the box. A click selects the grid sample nearest the strongest contribution along that ray. The value below the plot comes from that sample.
2. Choose **Slice**, select X, Y or Z and move the slider. The other two coordinates stay fixed. For an exact location use the zero-based index inputs. The labels beside the inputs give physical coordinates.
3. Choose **Surface**. Height now represents the scalar value on the selected slice. Its range uses the entire field so the scale stays fixed as you change slices. The H arrow denotes height. To read physical distances in all three directions, return to Slice or Volume.
4. Choose **Vectors**. Colors encode speed and arrows show the projected direction. A zero vector appears as a point. A nonzero vector pointing toward or away from the camera has a ring when the projected length is below one pixel. On larger grids the view draws a subset of arrows and always includes the selected sample.
5. Expand **Camera and clipping**. Axis limits use physical coordinates and snap inward to the available samples. Restrict one axis to a single coordinate for a cross section. Selection is constrained to the visible interval.

Drag to rotate or Shift-drag to pan. With the graph focused, the arrows orbit, Shift and arrows pan, + and − zoom, and Home resets. Reset restores the initial camera, clipping, view and selection.

## Plot your own grid

```text
let x = qty([0,2,5],"m")
let y = qty([0,3],"m")
let z = qty([0,4],"m")
let t = reshape(qty([290,294,300,287,291,297,302,306,312,299,303,309],"K"),[3,2,2])
plot surface x,y,z,t, title="Temperature"
plot surface x,y,to_matrix(t[:,:,1]), title="Upper slice"
```

The first axis varies fastest. Each axis needs at least two strictly increasing finite coordinates. The volume form takes a scalar array of shape `[nx,ny,nz]`. Add three matching arrays for the vector components. The spatial axes use the first axis's display unit. The components similarly use the first component's unit. Incompatible dimensions fail before rendering. Shape and index expressions must be dimensionless. The two-dimensional form maps rows to X and columns to Y. Without explicit axes, `plot surface matrix` uses row and column indices.

[Load the complete grid script](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/development/fields/grid.jm) to include velocity. The coordinates are intentionally uneven. The second X coordinate, 2 m, lies 40% of the way across the 5 m span. At (5, 3, 4) m the data should read 309 K and (3, −5, 4) m/s.

## Replay a camera

Choose **Save view** for JSON and **SVG** for a fixed 960 × 680 export. Open the same script in a fresh Studio session and choose **Load view**. The JSON stores the orientation, zoom, pan, clip indices, selection, mode and slice axis. It includes a grid checksum to catch a changed dataset. Keep the source with it. The camera file contains no field samples.

For a known result, open the complete grid script and load [this camera](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/studio-2829d6157362/fields-390-camera.json). Compare with the [reference slice](https://github.com/openIE-dev/jmax/blob/main/conformance/evidence/studio-2829d6157362/fields-1350-slice.svg). Y is fixed at 3 m, X is clipped to 0–2 m, and the marker is at (2, 3, 4) m. The expected temperature is 303 K. The velocity is (3, −2, 4) m/s.

The SVG embeds rendered pixels for the scalar layers and preserves labels, marker and camera metadata. Mesh pixels use the frontmost triangle. Volume samples use trilinear interpolation and bounded ray integration. Opacity and color are visual aids. Use original data for calculations. Changing browser engines can change encoded image bytes.

## Evidence

The [replay scripts](https://github.com/openIE-dev/jmax/tree/main/examples/conformance/development/fields) check 693 interpolated positions, all plume values, metre-to-centimetre equivalence and invalid field inputs. Two Chromium viewports, 390 and 1,350 pixels wide, exercise selection, clipping, all three slice axes and fresh-session recovery. The saved JSON and SVG matched byte for byte across those runs. The [ledger](./completion.md#track-m) also recalculates the projected position and depth of each visible sample in the saved slice.

[Download evidence](https://github.com/openIE-dev/jmax/tree/main/conformance/evidence/studio-2829d6157362) · [Study manifest](https://github.com/openIE-dev/jmax/blob/main/conformance/fields.json) · [Source for the plume](https://github.com/openIE-dev/jmax/blob/main/examples/conformance/development/fields/thermal.jm)
