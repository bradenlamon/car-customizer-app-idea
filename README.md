# car-customizer-app-idea

See wheels on a Kia K4 before buying them. Pick a trim, spin the car, add a wheel from a store link and its photo, and check whether it fits.

- `index.html`: the whole app.
- `car/`: the K4 images. A side view and a sheet of 36 angles for each trim. They come from kia.com and belong to Kia.
- `tools/`: scripts that turned those images into the sheets and worked out where the wheels sit at each angle. You only need them to add another car.

## Run it

    python3 -m http.server 8000

Open http://localhost:8000. Saving wheels, looking up specs and saving pictures only work when the app runs as a Claude artifact.

## Tools

They need numpy, scipy and Pillow. Put the original images in `frames/<trim>/01.png` to `36.png` (`lxs`, `ex`, `gt-line`, `gt-line-turbo`), then run these from the top folder:

    python3 tools/fit_wheels.py    # writes frames/wheels.json, the SPOTS table in index.html
    python3 tools/pack_spin.py     # writes car/<trim>-spin.webp
