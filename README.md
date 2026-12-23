# car-customizer-app-idea

See new wheels on a car before buying them. Add cars to your garage, replace or remove them, spin them around, add a wheel from a store link and its photo, and check whether it fits.

70 cars in 577 colors from Chevrolet, Hyundai, Kia and Mazda. Any other car works from your own photo.

- `index.html`: the whole app.
- `cars.json`: one line per car. Colors, factory wheel specs, and where the wheels sit at each angle.
- `tools/pack_cars.py`: turns a car's downloaded photos into the sheets the app loads. Needs Pillow.

The photos are not in this repository because they belong to the car makers. The app looks for them in `car/`, which git ignores.

## Run it

    python3 -m http.server 8000

Open http://localhost:8000. Without `car/` the car pictures will be blank. Looking up wheel specs only works when the app runs as a Claude artifact.

## cars.json

- `p`: photo number. Sheets are `car/<p>-<color>.webp`, 6 angles across, `n` angles in all, each `w` by `h` pixels.
- `per`: colors stacked in one file, if more than one.
- `spots`: for each angle, the wheels as center x, center y and the two axes of the ellipse. Empty when a new wheel can't be drawn at that angle.
- `rim`: factory wheel size in the photos. A color can have its own `rim` and `dy` when it is shown on a trim with bigger wheels.
- `alt`: a second photo shoot with its own spots, used by colors marked `alt`.
- `fit`: bolt pattern, center bore and factory sizes. `guess` lists numbers taken from a sister model.
