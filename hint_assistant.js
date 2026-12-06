(function () {
  "use strict";

  const requestedStages = new Map();
  const routePrefix = "/plugins/hint-assistant/api/challenges/";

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
      "Hints unlock after three incorrect submissions per stage. The assistant uses approved challenge material only.";

    const button = document.createElement("button");
    button.type = "button";
    button.className = "btn btn-outline-primary hint-assistant-button";
    button.textContent = "Request hint";

    const output = document.createElement("p");
    output.className = "hint-assistant-output mt-3 mb-0";
    output.setAttribute("aria-live", "polite");
    output.hidden = true;

    container.append(heading, explanation, button, output);
    submitRow.parentNode.insertBefore(container, submitRow);

    button.addEventListener("click", async function () {
      const stage = requestedStages.get(challengeId) || 1;
      if (stage > 3) {
        showMessage(container, "No further hint stages are available.", false);
        button.disabled = true;
        return;
      }

      button.disabled = true;
      button.textContent = "Generating a grounded hint...";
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
            body: JSON.stringify({ stage: stage }),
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
        showMessage(
          container,
          "Stage " +
            data.stage +
            ": " +
            data.hint +
            "\n\nBased on approved material: \"" +
            data.evidence +
            "\"",
          false
        );
        requestedStages.set(challengeId, stage + 1);
        button.textContent =
          stage === 3 ? "No further stages" : "Request next hint";
        if (stage === 3) button.disabled = true;
      } catch (_error) {
        showMessage(
          container,
          "The hint service could not be reached. Please try again later.",
          true
        );
      } finally {
        if (!button.textContent.includes("No further stages")) {
          button.disabled = false;
        }
      }
    });
  }

  const observer = new MutationObserver(mountAssistant);
  observer.observe(document.body, { childList: true, subtree: true });
  mountAssistant();
})();
