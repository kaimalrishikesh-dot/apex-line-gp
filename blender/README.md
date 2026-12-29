# Car bodies modelled in Blender

These scripts build the closed-car bodies (Le Mans prototype, GT, touring car, stock car) and the classic single-seater in Blender, then export them for the game.

How each body is made:

- **Cage:** a low-poly shape is lofted from cross-sections along the car. Window, light and grille panels are marked on the cage, and character lines are set as creases.
- **Smoothing:** subdivision surface turns the cage into the final smooth body.
- **Wheel arches:** cut out with booleans.
- **Glass and lights:** inset into the surface with framed edges.
- **Separate parts:** wings, splitters, diffusers, mirrors and exhausts are added on.

Each car is exported at two levels of detail. `export.py` packs the models compactly (16-bit positions, octahedral normals, delta-coded triangles, compressed with deflate) and `inject.py` puts them into the game.

Requires Blender 5.3 as a Python module (`pip install bpy==5.3.1`, Python 3.13):

    python build_all.py -- lmp,gt,tc,sc,classic
    python inject.py
    python run_preview2.py -- gt     # Cycles preview renders
