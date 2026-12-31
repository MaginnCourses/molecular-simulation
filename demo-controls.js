// Shared controls for the book's interactive (OJS) demos. See DECISIONS.md,
// decision 5n: every animated demo opens paused in its initial state, and
// the reader starts it with a Start button.

// A Start / Pause / Resume button for an animated demo.
//
// Its value is true while the demo runs. A demo's animation loop reads it
// through the view (`const run = viewof myRun; ... run.value`), so clicking
// it pauses or resumes the animation without restarting it. Call
// `button.stop()` to return it to "Start", for example when the demo is
// reset to its initial state.
export function startButton() {
  const form = document.createElement("form");
  form.className = "demo-controls";
  const button = document.createElement("button");
  button.type = "button";
  form.append(button);
  form.value = false;
  let started = false;
  const label = () => {
    button.textContent = form.value ? "Pause" : started ? "Resume" : "Start";
  };
  button.onclick = () => {
    form.value = !form.value;
    if (form.value) started = true;
    label();
    form.dispatchEvent(new Event("input", {bubbles: true}));
  };
  form.stop = () => {
    form.value = false;
    started = false;
    label();
  };
  label();
  return form;
}

// Wait while a demo is paused: resolves after 0.1 s, so a paused animation
// loop checks back ten times a second instead of redrawing every frame.
export function pauseTick() {
  return new Promise((resolve) => setTimeout(resolve, 100));
}

// One panel of a multi-panel demo, headed by its label, e.g. "(a)".
//
// Demo panels sit side by side on a wide screen and wrap one under
// another on a narrow one, so captions and text refer to them by label,
// never as "left" or "right" (DECISIONS.md, decision 5r).
export function demoPanel(label, content) {
  const div = document.createElement("div");
  div.className = "demo-panel";
  const tag = document.createElement("div");
  tag.className = "demo-panel-label";
  tag.textContent = `(${label})`;
  div.append(tag, content);
  return div;
}
