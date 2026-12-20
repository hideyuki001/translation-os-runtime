"use strict";

const form = document.querySelector("#verification-form");
const button = document.querySelector("#verify-button");
const formError = document.querySelector("#form-error");
const result = document.querySelector("#result");
const label = document.querySelector("#decision-label");
const summary = document.querySelector("#decision-summary");
const secondarySummary = document.querySelector("#secondary-summary");
const issueCount = document.querySelector("#issue-count");
const issues = document.querySelector("#issues");
const technicalMetadata = document.querySelector("#technical-metadata");

const ABSENCE_COPY = Object.freeze({
  NO_TARGET_REALIZATION: "No corresponding text in the submitted translation",
  NO_SOURCE_CORRESPONDENCE: "No corresponding source text",
  NOT_AVAILABLE: "Exact evidence is not available for display",
});

function clearChildren(node) {
  while (node.firstChild) node.removeChild(node.firstChild);
}

function paragraph(text, className) {
  const node = document.createElement("p");
  node.className = className || "";
  node.textContent = text;
  return node;
}

function evidencePanel(heading, evidence) {
  const panel = document.createElement("section");
  panel.className = "evidence-panel";
  const title = document.createElement("h4");
  title.textContent = heading;
  panel.appendChild(title);
  const evidenceText = evidence.status === "EXACT_SPAN"
    ? evidence.text
    : ABSENCE_COPY[evidence.status];
  panel.appendChild(paragraph(evidenceText || "Exact evidence is not available for display", "evidence-text"));
  if (evidence.status === "EXACT_SPAN") {
    panel.appendChild(paragraph(`Offsets [${evidence.start}, ${evidence.end})`, "coordinates"));
  }
  return panel;
}

function issueCard(issue) {
  const card = document.createElement("article");
  card.className = "issue-card";
  card.dataset.issueId = issue.issue_id;
  card.appendChild(paragraph(issue.category.replaceAll("_", " "), "category"));
  const title = document.createElement("h3");
  title.textContent = issue.title;
  card.appendChild(title);
  card.appendChild(paragraph(issue.explanation));

  const evidenceGrid = document.createElement("div");
  evidenceGrid.className = "evidence-grid";
  evidenceGrid.appendChild(evidencePanel("Source evidence", issue.source_evidence));
  evidenceGrid.appendChild(evidencePanel("Translation evidence", issue.target_evidence));
  card.appendChild(evidenceGrid);


  const details = document.createElement("details");
  details.className = "technical";
  const detailsTitle = document.createElement("summary");
  detailsTitle.textContent = "Technical evidence";
  details.appendChild(detailsTitle);
  const block = document.createElement("pre");
  block.textContent = JSON.stringify(issue.technical_evidence, null, 2);
  details.appendChild(block);
  card.appendChild(details);
  return card;
}

function renderResult(payload) {
  clearChildren(issues);
  result.dataset.decision = payload.decision;
  label.textContent = payload.decision_label;
  summary.textContent = payload.summary;
  secondarySummary.hidden = payload.decision !== "NOT_VERIFIED";
  secondarySummary.textContent = payload.decision === "NOT_VERIFIED"
    ? "No translation-quality decision was made."
    : "";
  issueCount.hidden = payload.issue_count === null;
  issueCount.textContent = payload.issue_count === null
    ? ""
    : `${payload.issue_count} ${payload.issue_count === 1 ? "issue" : "issues"}`;
  for (const issue of payload.checks) issues.appendChild(issueCard(issue));
  technicalMetadata.textContent = JSON.stringify(payload.technical_metadata, null, 2);
  document.querySelector("#result-technical").open = false;
  result.hidden = false;
  result.scrollIntoView({ block: "start", behavior: "smooth" });
}

let revision = 0;
form.addEventListener("input", () => {
  revision++;
  result.hidden = true;
  formError.hidden = true;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const submitted = ++revision;
  result.hidden = true;
  formError.hidden = true;
  formError.textContent = "";
  const sourceText = document.querySelector("#source-text").value;
  const targetText = document.querySelector("#target-text").value;
  if (!sourceText.trim() || !targetText.trim()) {
    formError.textContent = "Enter both the source text and submitted translation.";
    formError.hidden = false;
    return;
  }

  const requestBody = {
    source_text: sourceText,
    target_text: targetText,
    domain_id: document.querySelector("#domain-id").value,
    purpose_id: document.querySelector("#purpose-id").value || null,
  };
  button.disabled = true;
  button.textContent = "Verifying…";
  try {
    const response = await fetch("/v1/verifications", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(requestBody),
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.message || "Verification could not be completed.");
    }
    if (submitted === revision) renderResult(payload);
  } catch (error) {
    if (submitted !== revision) return;
    result.hidden = true;
    formError.textContent = error instanceof Error
      ? error.message
      : "Verification could not be completed.";
    formError.hidden = false;
  } finally {
    button.disabled = false;
    button.textContent = "Verify translation";
  }
});
