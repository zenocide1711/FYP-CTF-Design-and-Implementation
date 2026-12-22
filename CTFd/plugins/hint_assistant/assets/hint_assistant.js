(function () {
  "use strict";

  const routePrefix = "/plugins/hint-assistant/api/challenges/";
  const synthesisStoragePrefix = "hint-assistant-synthesis-v2-";

  function getSavedSynthesis(challengeId) {
    try {
      return window.sessionStorage.getItem(synthesisStoragePrefix + challengeId);
    } catch (error) {
      console.warn("Could not restore the combined hint.", error);
      return null;
    }
  }

  function saveSynthesis(challengeId, synthesis) {
    try {
      window.sessionStorage.setItem(
        synthesisStoragePrefix + challengeId,
        synthesis
      );
    } catch (error) {
      console.warn("Could not save the combined hint.", error);
    }
  }

  function showMessage(container, text, isError) {
    const output = container.querySelector(".hint-assistant-output");
    output.textContent = text;
    output.classList.toggle("text-danger", Boolean(isError));
    output.classList.toggle("text-success", !isError);
    output.hidden = false;
  }

  function mountAssistant() {
    const modal = document.getElementById("challenge-window");
    if (!modal) return;

    const challengeIdInput = modal.querySelector("#challenge-id");
    const challengePane = modal.querySelector("#challenge");
    const submitRow = challengePane && challengePane.querySelector(".submit-row");
    if (!challengeIdInput || !submitRow) return;
    if (challengePane.querySelector(".hint-assistant")) return;

    const challengeId = Number(challengeIdInput.value);
    if (!Number.isInteger(challengeId) || challengeId < 1) return;

    const container = document.createElement("section");
    container.className = "hint-assistant alert alert-light mt-3";
    container.setAttribute("aria-label", "AI challenge hints");

    const heading = document.createElement("h4");
    heading.textContent = "AI learning hint";

    const explanation = document.createElement("p");
    explanation.textContent =
      "Unlock all three challenge hints and make three incorrect submissions, then ask the assistant to connect them.";

    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn btn-outline-primary hint-assistant-button";
    button.textContent = "Combine my three hints";

    const output = document.createElement("p");
    output.className = "hint-assistant-output mt-3 mb-0";
    output.setAttribute("aria-live", "polite");
    output.hidden = true;

    container.append(heading, explanation, button, output);
    submitRow.parentNode.insertBefore(container, submitRow);
    const savedSynthesis = getSavedSynthesis(challengeId);
    if (savedSynthesis) {
      showMessage(container, "Combined hint: " + savedSynthesis, false);
      button.textContent = "Hints combined";
      button.disabled = true;
    }

    button.addEventListener("click", async function () {
      button.disabled = true;
      button.textContent = "Combining all three hints...";
      try {
        const root = (window.init && window.init.urlRoot) || "";
        const response = await fetch(
          root.replace(/\/$/, "") +
            routePrefix +
            challengeId +
            "/hint",
          {
            method: "POST",
            credentials: "same-origin",
            headers: {
              Accept: "application/json",
              "Content-Type": "application/json",
              "CSRF-Token": (window.init && window.init.csrfNonce) || "",
            },
            body: JSON.stringify({ stage: 4 }),
          }
        );
        const result = await response.json();
        if (!response.ok) {
          if (
            result.error === "hint_locked" &&
            result.data &&
            Number.isInteger(result.data.attempts_remaining)
          ) {
            showMessage(
              container,
              "Try again after " +
                result.data.attempts_remaining +
                " more incorrect submission(s).",
              true
            );
          } else if (result.error === "assistant_unavailable") {
            showMessage(
              container,
              "The local hint model is unavailable. Please try again later.",
              true
            );
          } else if (result.error === "hint_material_missing") {
            showMessage(
              container,
              "No approved learning material is configured for this challenge.",
              true
            );
          } else if (result.error === "hint_stages_incomplete") {
            showMessage(
              container,
              "Unlock all three challenge hints before combining them.",
              true
            );
          } else {
            showMessage(
              container,
              "A safe hint could not be generated for this request.",
              true
            );
          }
          return;
        }

        const data = result.data;
        showMessage(container, "Combined hint: " + data.hint, false);
        saveSynthesis(challengeId, data.hint);
        button.textContent = "Hints combined";
        button.disabled = true;
      } catch (_error) {
        showMessage(
          container,
          "The hint service could not be reached. Please try again later.",
          true
        );
      } finally {
        if (button.textContent !== "Hints combined") {
          button.disabled = false;
        }
      }
    });
  }

  const observer = new MutationObserver(mountAssistant);
  observer.observe(document.body, { childList: true, subtree: true });
  mountAssistant();
})();
