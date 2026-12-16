"use strict";

const form = document.querySelector("#search-form");
const input = document.querySelector("#query");
const button = document.querySelector("#search-button");
const resultsSection = document.querySelector("#results-section");
const results = document.querySelector("#results");
const charCount = document.querySelector("#char-count");
const resultTemplate = document.querySelector("#result-template");

input.addEventListener("input", () => {
  charCount.textContent = `${input.value.length} / 2000`;
});

input.addEventListener("keydown", (event) => {
  if (
    event.key === "Enter" &&
    (event.ctrlKey || event.metaKey) &&
    !button.disabled
  ) {
    event.preventDefault();
    form.requestSubmit();
  }
});

document.querySelectorAll(".example-chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    input.value = chip.dataset.query || "";
    charCount.textContent = `${input.value.length} / 2000`;
    input.focus();
  });
});

function showState(title, message, kind = "") {
  results.replaceChildren();
  const card = document.createElement("article");
  card.className = `state-card ${kind}`.trim();
  const heading = document.createElement("h3");
  heading.textContent = title;
  const paragraph = document.createElement("p");
  paragraph.textContent = message;
  card.append(heading, paragraph);
  results.append(card);
}

function renderResult(item, index) {
  const fragment = resultTemplate.content.cloneNode(true);
  const card = fragment.querySelector(".result-card");
  card.style.animationDelay = `${Math.min(index * 70, 350)}ms`;
  fragment.querySelector(".scheme-name").textContent = item.scheme_name;
  fragment.querySelector(".section-name").textContent = item.section;
  fragment.querySelector(".passage-text").textContent = item.passage;
  fragment.querySelector(".source-name").textContent = item.publisher;
  fragment.querySelector(".language-label").textContent =
    item.language === "hi" ? "हिन्दी" : "English";
  fragment.querySelector(".source-link").href = item.source_url;
  fragment.querySelector(".last-checked").textContent =
    `Source checked ${item.accessed_at} · Meaning similarity ${Math.round(item.similarity * 100)}% (not eligibility)`;
  return fragment;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const query = input.value.trim();
  if (query.length < 2) {
    showState("Add a little more detail", "Write at least two characters so we can search for the right information.", "empty");
    input.focus();
    return;
  }

  button.disabled = true;
  resultsSection.setAttribute("aria-busy", "true");
  results.replaceChildren();
  const loading = document.createElement("div");
  loading.className = "loading-card";
  const spinner = document.createElement("span");
  spinner.className = "spinner";
  spinner.setAttribute("aria-hidden", "true");
  const loadingText = document.createElement("span");
  loadingText.textContent = "Searching official scheme information…";
  loading.append(spinner, loadingText);
  results.append(loading);

  try {
    const response = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query, top_k: 5 }),
    });
    const payload = await response.json();
    if (!response.ok) {
      showState("Search needs attention", payload.detail || "The search service could not complete your request.", "error");
      return;
    }
    results.replaceChildren();
    if (payload.no_reliable_match) {
      showState(
        "No close match in this collection",
        "Try describing the need another way, or check the official department websites. This collection covers selected central farmer schemes, not every available programme.",
        "empty",
      );
      return;
    }
    payload.results.forEach((item, index) => results.append(renderResult(item, index)));
  } catch {
    showState("Connection interrupted", "We could not reach the search service. Check your connection and try again.", "error");
  } finally {
    button.disabled = false;
    resultsSection.setAttribute("aria-busy", "false");
  }
});
