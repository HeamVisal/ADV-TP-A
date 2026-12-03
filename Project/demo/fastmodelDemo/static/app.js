"use strict";

const searchInput = document.querySelector("#song-search");
const searchResults = document.querySelector("#search-results");
const searchMessage = document.querySelector("#search-message");
const favoriteList = document.querySelector("#favorites");
const recommendButton = document.querySelector("#recommend-button");
const exampleButton = document.querySelector("#example-button");
const recommendations = document.querySelector("#recommendations");
const resultMessage = document.querySelector("#results-message");
const emptyResults = document.querySelector("#results-empty");
const resultsPanel = document.querySelector(".results-panel");
let favorites = [];
let ready = false;
let busy = false;
let searchTimer;
let searchController;
let recommendationController;
let requestNumber = 0;

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function initials(artist) {
  return Array.from(artist || "♪").slice(0, 2).join("").toLocaleUpperCase();
}

function songCopy(song, includeAlbum = false) {
  const copy = element("span", "song-copy");
  const title = element("span", "song-title", song.title);
  title.title = song.title;
  const artist = element("span", "song-artist", song.artist);
  artist.title = song.artist;
  copy.append(title, artist);
  if (includeAlbum && song.album) {
    const album = element("span", "song-album", song.album);
    album.title = song.album;
    copy.append(album);
  }
  return copy;
}

async function api(path, options = {}) {
  const response = await fetch(path, options);
  const data = await response.json();
  if (!response.ok) {
    const message = typeof data.detail === "string" ? data.detail : "Please check your selection and try again.";
    throw new Error(message);
  }
  return data;
}

function mode() {
  return document.querySelector('input[name="mode"]:checked').value;
}

function refreshControls() {
  recommendButton.disabled = !ready || !favorites.length || busy;
  exampleButton.disabled = !ready || busy;
  searchInput.disabled = !ready || favorites.length >= 5;
  document.querySelector("#selection-count").textContent = `${favorites.length} / 5`;
  document.querySelector("#button-label").textContent = busy ? "Finding your five…" : "Find my five";
  resultsPanel.setAttribute("aria-busy", String(busy));
}

function clearResults() {
  requestNumber += 1;
  recommendationController?.abort();
  busy = false;
  recommendations.replaceChildren();
  recommendations.hidden = true;
  emptyResults.hidden = false;
  resultMessage.hidden = true;
  refreshControls();
}

function renderFavorites() {
  favoriteList.replaceChildren();
  for (const song of favorites) {
    const row = element("li", "favorite");
    const tile = element("span", "song-tile", initials(song.artist));
    tile.setAttribute("aria-hidden", "true");
    const remove = element("button", "remove-song", "×");
    remove.type = "button";
    remove.setAttribute("aria-label", `Remove ${song.title}`);
    remove.addEventListener("click", () => {
      favorites = favorites.filter((item) => item.id !== song.id);
      clearResults();
      renderFavorites();
      searchMessage.textContent = "Choose up to five songs from the demo catalogue.";
    });
    row.append(tile, songCopy(song), remove);
    favoriteList.append(row);
  }
  document.querySelector("#favorites-empty").hidden = favorites.length > 0;
  refreshControls();
}

function addFavorite(song) {
  if (favorites.length >= 5 || favorites.some((item) => item.id === song.id)) return;
  favorites.push(song);
  clearResults();
  renderFavorites();
  searchController?.abort();
  clearTimeout(searchTimer);
  searchInput.value = "";
  searchResults.hidden = true;
  searchResults.replaceChildren();
  searchMessage.textContent = favorites.length === 5 ? "Five picks selected. Your next mix is ready to find." : "Nice pick. Add another, or find your five.";
  if (favorites.length < 5) searchInput.focus();
}

searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchController?.abort();
  searchResults.hidden = true;
  searchResults.replaceChildren();
  const query = searchInput.value.trim();
  if (query.length < 2) {
    searchMessage.textContent = "Type at least two characters to search.";
    return;
  }
  searchMessage.textContent = "Searching the collection…";
  searchTimer = setTimeout(async () => {
    const controller = new AbortController();
    searchController = controller;
    try {
      const data = await api(`/api/search?q=${encodeURIComponent(query)}`, { signal: controller.signal });
      if (controller.signal.aborted || query !== searchInput.value.trim()) return;
      for (const song of data.songs) {
        const item = element("li");
        const button = element("button", "search-result");
        button.type = "button";
        const selected = favorites.some((favorite) => favorite.id === song.id);
        button.disabled = selected || favorites.length >= 5;
        button.setAttribute("aria-label", `${selected ? "Selected" : "Add"} ${song.title} by ${song.artist}`);
        button.append(songCopy(song), element("span", "add-label", selected ? "✓" : "+"));
        button.addEventListener("click", () => addFavorite(song));
        item.append(button);
        searchResults.append(item);
      }
      searchResults.hidden = !data.songs.length;
      searchMessage.textContent = data.songs.length ? "Choose a song below to add it." : "No matches in this demo collection. Try another song or artist.";
    } catch (error) {
      if (error.name !== "AbortError") searchMessage.textContent = "Search unavailable. Check that the local demo is running.";
    }
  }, 250);
});

async function findRecommendations() {
  if (!ready || !favorites.length) return;
  recommendationController?.abort();
  const controller = new AbortController();
  recommendationController = controller;
  const currentRequest = ++requestNumber;
  busy = true;
  resultMessage.classList.remove("is-success");
  resultMessage.hidden = true;
  recommendations.hidden = true;
  emptyResults.hidden = false;
  refreshControls();
  try {
    const data = await api("/api/recommend", {
      method: "POST", signal: controller.signal,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ favorites: favorites.map((song) => song.id), mode: mode() }),
    });
    if (currentRequest !== requestNumber) return;
    recommendations.replaceChildren();
    data.songs.forEach((song, index) => {
      const row = element("li", "recommendation");
      row.style.animationDelay = `${index * 45}ms`;
      const tile = element("span", "song-tile", initials(song.artist));
      tile.setAttribute("aria-hidden", "true");
      const link = element("a", "listen-link", "Search YouTube");
      link.href = `https://www.youtube.com/results?search_query=${encodeURIComponent(`${song.title} ${song.artist}`)}`;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.setAttribute("aria-label", `Search YouTube for ${song.title} by ${song.artist} (opens a new tab)`);
      row.append(element("span", "rank", String(index + 1).padStart(2, "0")), tile, songCopy(song, true), link);
      recommendations.append(row);
    });
    emptyResults.hidden = true;
    recommendations.hidden = false;
    document.querySelector("#results-caption").textContent = data.mode === "als" ? "Five finds, shaped by your selected songs." : "Popular in the training collection, with your picks excluded.";
    resultMessage.textContent = "Your five recommendations are ready.";
    resultMessage.classList.add("is-success");
    resultMessage.hidden = false;
  } catch (error) {
    if (error.name !== "AbortError" && currentRequest === requestNumber) {
      resultMessage.textContent = error instanceof TypeError ? "Could not reach the demo. Check the local server and try again." : error.message;
      resultMessage.hidden = false;
    }
  } finally {
    if (currentRequest === requestNumber) {
      busy = false;
      refreshControls();
    }
  }
}

recommendButton.addEventListener("click", findRecommendations);

document.querySelectorAll('input[name="mode"]').forEach((input) => {
  input.addEventListener("change", () => {
    const hadResults = !recommendations.hidden || busy;
    clearResults();
    document.querySelector("#results-caption").textContent = mode() === "als" ? "Five finds, based on your picks." : "Popular songs from the training collection.";
    if (hadResults && favorites.length) findRecommendations();
  });
});

exampleButton.addEventListener("click", async () => {
  exampleButton.disabled = true;
  searchController?.abort();
  clearTimeout(searchTimer);
  try {
    const data = await api("/api/example");
    favorites = data.songs;
    searchInput.value = "";
    searchResults.hidden = true;
    clearResults();
    renderFavorites();
    searchMessage.textContent = "An example taste to explore. Swap any song to make it yours.";
    await findRecommendations();
  } catch (error) {
    searchMessage.textContent = error.message || "Could not load an example. Try searching instead.";
  } finally {
    refreshControls();
  }
});

async function start() {
  try {
    const data = await api("/api/status");
    ready = data.ready;
    if (ready && data.years?.length) {
      const years = data.years;
      const label = years.length === 1 ? String(years[0]) : `${years[0]}–${years[years.length - 1]}`;
      document.querySelector(".year-label").textContent = `${label} collection`;
    }
    document.querySelector("#catalogue-label").textContent = ready ? `${data.songs.toLocaleString()} songs in this demo collection` : "The collection is unavailable";
    if (!ready) throw new Error("Model unavailable. Finish the training notebook, then restart the demo.");
  } catch (error) {
    const message = document.querySelector("#connection-message");
    message.textContent = error.message === "Failed to fetch" ? "Could not connect. Start the local demo server and reload this page." : error.message;
    message.hidden = false;
  }
  refreshControls();
}

start();
