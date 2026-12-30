# Spectrometer Analyser

A web application that turns a photograph of a dispersed spectrum (prism, grating or spectroscope) into an intensity profile, detects spectral peaks, and maps pixel positions to wavelengths with a two-point calibration.

<p align="center">
  <img src="docs/images/pipeline_example.png" width="100%" alt="Pipeline: input photo with crop region, cropped and rotated band, intensity profile with detected peaks">
</p>
<p align="center"><em>Analysis pipeline on one of the sample photos in <code>static/uploads/</code>, produced with the functions in <code>src/core.py</code> (script: <code>scripts/make_pipeline_figure.py</code>). Peak positions are in pixels; wavelengths require the calibration step.</em></p>

## How it works

```mermaid
flowchart LR
    A["Spectrum photo<br/>JPG / PNG / BMP"] --> B["Crop and rotate<br/>select the spectral band"]
    B --> C["Intensity profile<br/>1D profile along dispersion axis,<br/>optional Gaussian smoothing"]
    C --> D["Peak detection<br/>scipy.signal.find_peaks"]
    D --> E["Two-point calibration<br/>pixel to wavelength (linear)"]
    E --> F["Calibrated spectrum,<br/>peak table, colour names"]
```

| Stage | Implementation (`src/core.py`) |
|---|---|
| Load / crop | `load_image` (OpenCV, BGR to RGB), `crop_image` (array slicing); rotation by 90° steps with `np.rot90` |
| Profile | `compute_intensity_profile` (sum or mean along the non-dispersion axis, Gaussian smoothing via `scipy.ndimage.gaussian_filter1d`); `compute_rgb_profiles` for per-channel profiles |
| Peaks | `detect_peaks` wraps `scipy.signal.find_peaks` with height, distance, prominence and relative-height parameters |
| Calibration | `linear_calibration` solves `wavelength = slope * pixel + intercept` from two (pixel, wavelength) pairs; `apply_calibration` maps pixel arrays |
| Labelling | `get_color_name` maps a wavelength to Violet / Blue / Green / Yellow / Orange / Red |

The Flask backend (`app.py`) exposes this pipeline; the browser front end (`templates/index.html`, `static/*.js`, Chart.js) provides the crop tool, plots, comparison view and CSV export. Calibration requests that would produce wavelengths outside 300-1000 nm are rejected (see `FIXES_APPLIED.md` for the bug this fixed).

## Features

- Image upload (16 MB limit), interactive crop and 90° rotation.
- 1D intensity and RGB profiles with adjustable smoothing and peak-detection sensitivity.
- Two-point wavelength calibration, for example with known H-alpha (656 nm) and H-beta (486 nm) lines, with validation of the result.
- Comparison mode for two spectra (A and B) with separate calibration.
- CSV export from the front end.
- Alternative desktop interface in Tkinter/Matplotlib (`src/main.py`, `src/gui.py`).

## Usage

```bash
git clone https://github.com/fady-nasser/Spectroscope_analyser.git
cd Spectroscope_analyser
python -m venv venv && source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py                                        # open http://localhost:5000
```

Workflow: load an image, crop to the spectral band, rotate if needed so the dispersion axis is horizontal, click **Analyze**, then choose two detected peaks, enter their known wavelengths and click **Calibrate**.

Backend endpoints: `POST /api/upload`, `POST /api/rotate`, `POST /api/analyze`, `POST /api/calibrate`.

## Tests

```bash
python -m pytest tests/test_core.py -v     # 3 tests, passing
```

`test_api.py` in the repository root exercises the API endpoints.

## Repository layout

```
app.py              Flask application and API
src/core.py         Image processing, peak detection, calibration
src/gui.py, main.py Tkinter desktop interface
templates/, static/ Web front end (HTML, CSS, JavaScript with Chart.js)
scripts/            Figure generation for this README
tests/              Unit tests for core algorithms
FIXES_APPLIED.md    Notes on the calibration validation fix
```

The repository is detected by GitHub as mostly JavaScript because the browser front end in `static/` is larger than the Python code; the analysis itself is in Python (`src/core.py`, OpenCV, NumPy, SciPy).

## Known limitations

- The front end contains a live-camera toggle that requests `/video_feed`, but this version of `app.py` does not implement that endpoint, so live camera capture is not functional here.
- Calibration is linear and uses two points only; there is no non-linear dispersion model.
- Sample images are phone photographs of a rainbow projection, so absolute wavelength accuracy depends entirely on the reference lines you choose.

## Authors

Developed at the Faculty of Engineering, Cairo University, by:

- Fady Nasser
- Seifeldin Amr
- Joyce Wael
- Islam Elrefaey

## License

Released under the [MIT License](LICENSE).
