"""Local MusicMatch demo using the saved fast ALS model."""

import json
import logging
import os
import threading
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.staticfiles import StaticFiles
from implicit.cpu.als import AlternatingLeastSquares
from pydantic import BaseModel, Field, StrictInt
from scipy.sparse import csr_matrix, load_npz
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
combined_dir = HERE.parent.parent / "Models/fast_als_2022_2026"
default_model_dir = (
    combined_dir if (combined_dir / "run_summary.json").is_file()
    else HERE.parent.parent / "Models/fast_als_2026"
)
MODEL_DIR = Path(os.environ.get(
    "MUSICMATCH_MODEL_DIR",
    str(default_model_dir),
))
TOP_K = 5


class Recommender:
    def __init__(self, directory: Path):
        with threadpool_limits(limits=1, user_api="blas"):
            self.model = AlternatingLeastSquares.load(directory / "als_model.npz")
        self.model.num_threads = 1
        self.history = load_npz(directory / "train_user_items.npz").tocsr()
        self.songs = pd.read_parquet(directory / "songs.parquet")
        self.popularity = np.load(directory / "popularity_order.npy", allow_pickle=False)
        summary_path = directory / "run_summary.json"
        summary = json.loads(summary_path.read_text()) if summary_path.is_file() else {}
        self.years = summary.get("years") or [summary.get("year", 2026)]
        count = len(self.songs)

        # All saved files must describe the same ordered song catalogue.
        if not np.array_equal(self.songs["item_index"], np.arange(count)):
            raise ValueError("The saved catalogue indices do not match its row order.")
        if self.history.shape != (len(self.model.user_factors), count):
            raise ValueError("The saved history and model have different dimensions.")
        if len(self.model.item_factors) != count or count < TOP_K + 5:
            raise ValueError("The saved model has an incompatible catalogue.")
        if not np.issubdtype(self.popularity.dtype, np.integer):
            raise ValueError("Popularity indices must be integers.")
        if not np.array_equal(np.sort(self.popularity), np.arange(count)):
            raise ValueError("The saved popularity order is incomplete.")

        self.songs[["title", "artist", "album"]] = (
            self.songs[["title", "artist", "album"]].fillna("")
        )
        self.search_text = (
            self.songs["title"] + " " + self.songs["artist"]
        ).str.casefold()
        self.lock = threading.Lock()

    def song(self, index: int) -> dict:
        row = self.songs.iloc[int(index)]
        return {
            "id": int(index), "title": str(row["title"]),
            "artist": str(row["artist"]), "album": str(row["album"]),
        }

    def search(self, query: str) -> list[dict]:
        words = query.strip().casefold().split()
        if len(query.strip()) < 2:
            return []
        matches = pd.Series(True, index=self.songs.index)
        for word in words:
            matches &= self.search_text.str.contains(word, regex=False, na=False)
        return [self.song(i) for i in self.songs.index[matches][:12]]

    def example(self) -> list[dict]:
        # Use real training songs, rather than made-up demo titles.
        row = self.history[0]
        order = np.argsort(-row.data, kind="stable")
        return [self.song(i) for i in row.indices[order][:3]]

    def recommend(self, favorites: list[int], mode: str) -> list[dict]:
        favorites = list(dict.fromkeys(favorites))
        if any(i < 0 or i >= len(self.songs) for i in favorites):
            raise HTTPException(422, "Choose songs from the search results.")

        if mode == "popularity":
            selected = set(favorites)
            ids = [int(i) for i in self.popularity if int(i) not in selected][:TOP_K]
        else:
            # Infer a temporary taste profile. The saved model is not retrained.
            confidence = np.full(len(favorites), 1 + np.log1p(1), dtype=np.float32)
            profile = csr_matrix(
                (confidence, (np.zeros(len(favorites), dtype=int), favorites)),
                shape=(1, len(self.songs)), dtype=np.float32,
            )
            with self.lock, threadpool_limits(limits=1, user_api="blas"):
                ids, scores = self.model.recommend(
                    0, profile, N=TOP_K,
                    filter_already_liked_items=True,
                    recalculate_user=True,
                )
            if not np.isfinite(scores).all():
                raise RuntimeError("The model returned invalid scores.")

        ids = [int(i) for i in ids]
        if len(ids) != TOP_K or len(set(ids)) != TOP_K or set(ids) & set(favorites):
            raise RuntimeError("The model did not return five new catalogue items.")
        if any(i < 0 or i >= len(self.songs) for i in ids):
            raise RuntimeError("The model returned an unknown catalogue item.")
        return [self.song(i) for i in ids]


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.recommender = None
    try:
        app.state.recommender = Recommender(MODEL_DIR)
    except (OSError, ValueError, KeyError, RuntimeError):
        logging.exception("Could not load the MusicMatch model from %s", MODEL_DIR)
    yield


app = FastAPI(title="MusicMatch Fast Model Demo", lifespan=lifespan)


class RecommendationRequest(BaseModel):
    favorites: list[StrictInt] = Field(min_length=1, max_length=5)
    mode: Literal["als", "popularity"] = "als"


def get_model(request: Request) -> Recommender:
    model = request.app.state.recommender
    if model is None:
        raise HTTPException(
            503, "Model unavailable. Finish the training notebook, then restart the demo."
        )
    return model


@app.get("/api/status")
def status(request: Request):
    model = request.app.state.recommender
    years = model.years if model else []
    return {
        "ready": model is not None, "songs": len(model.songs) if model else 0,
        "years": years, "year": years[-1] if years else None,
    }


@app.get("/api/search")
def search(request: Request, q: str = Query(default="", max_length=120)):
    return {"songs": get_model(request).search(q)}


@app.get("/api/example")
def example(request: Request):
    return {"songs": get_model(request).example()}


@app.post("/api/recommend")
def recommend(request: Request, body: RecommendationRequest):
    try:
        songs = get_model(request).recommend(body.favorites, body.mode)
    except RuntimeError:
        logging.exception("Recommendation failed")
        raise HTTPException(500, "Could not generate a mix. Try a different selection.") from None
    return {"songs": songs, "mode": body.mode}


app.mount("/", StaticFiles(directory=HERE / "static", html=True), name="website")
