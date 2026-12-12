# MusicMatch fast-model demo

A small local website that uses the model saved by
[fastModelTraining.ipynb](../../fastModelTraining.ipynb).

Search for songs or artists, choose one to five favourite songs, and get
five recommendations. Switch between **Personalised** (ALS) and **Popular picks**
(distinct training listeners). **Try an example** supplies three real songs.

The ALS model creates a temporary taste profile from your picks. It does not
retrain or change the saved model. Selected songs are excluded from the results.
Your selections are not saved between visits.

## Run locally

Run these commands from the project directory, `ADVProgrm/Project/`:

```bash
conda activate Py311-TF
python -m pip install -r demo/fastmodelDemo/requirements.txt
python -m uvicorn app:app --app-dir demo/fastmodelDemo --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. Keep the terminal running.
Press **Ctrl+C** in that terminal to stop the website.

Open the page through this address. Opening `index.html` directly cannot access
the recommendation API.

## Required model files

The updated training notebook saves these files under
`Models/fast_als_2022_2026/`:

- `als_model.npz`
- `train_user_items.npz`
- `songs.parquet`
- `popularity_order.npy`
- `run_summary.json`

The demo prefers the combined 2022–2026 bundle when its summary file exists.
Until then, it uses the earlier `Models/fast_als_2026/` bundle if available.
Restart the demo server after retraining. The page shows the loaded model's years.

The website only loads this saved bundle. There is no need to rerun preprocessing
or training each time you start it. It does not load the large raw dataset.

If the files are elsewhere, set `MUSICMATCH_MODEL_DIR` to the bundle directory
before starting the server. The server checks that the saved catalogue, history,
popularity order, and model dimensions agree.

## What to expect

- Search covers the filtered training catalogue; its size is shown on the page.
- Missing artists or songs cannot be added by typing a name manually.
- Personalised recommendations reflect patterns from the quick model.
- Popular picks exclude your selected songs but do not otherwise depend on taste.
- The app knows only your current picks, not your full personal listening history.
- Items are distinct by the catalogue's recording IDs. Different IDs can still
  describe the same real-world song.
- Album tiles use artist initials. They are not downloaded cover art.
- **Search YouTube** opens a song search in a new tab; no audio is hosted here.
- This demo is designed for a local computer. It has no accounts or database.

## Tests

From the project directory (`ADVProgrm/Project/`), after installing the requirements:

```bash
python -m unittest discover -s demo/fastmodelDemo -p 'test_*.py' -v
```

Tests use the real saved model. They cover search, both recommendation methods,
input validation, exclusion of selected songs, missing model files, and serving
the website. They do not retrain or modify the model.

## Run with Docker

From the project directory (`ADVProgrm/Project/`):

```bash
docker build -t musicmatch-fast demo/fastmodelDemo
docker run --rm -p 127.0.0.1:8000:8000 \
  -v "$PWD/Models/fast_als_2022_2026:/models:ro" \
  -e MUSICMATCH_MODEL_DIR=/models \
  musicmatch-fast
```

Open **http://127.0.0.1:8000**. The model folder is mounted read-only and is not
copied into the image.
