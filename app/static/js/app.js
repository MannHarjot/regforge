// RegForge — Minimal JS
// No frameworks. No jQuery. Vanilla only.

// ── Drop-zone file upload ────────────────────────────────────
(function () {
  const zone = document.getElementById('drop-zone');
  const input = document.getElementById('file-input');
  const label = document.getElementById('drop-zone-filename');
  if (!zone || !input) return;

  input.addEventListener('change', function () {
    if (input.files.length > 0) {
      label.textContent = '📄 ' + input.files[0].name;
    }
  });

  zone.addEventListener('dragover', function (e) {
    e.preventDefault();
    zone.classList.add('drag-over');
  });

  zone.addEventListener('dragleave', function () {
    zone.classList.remove('drag-over');
  });

  zone.addEventListener('drop', function (e) {
    e.preventDefault();
    zone.classList.remove('drag-over');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      // Validate .rdl extension
      if (!files[0].name.endsWith('.rdl')) {
        alert('Only .rdl files are accepted.');
        return;
      }
      // Assign to file input via DataTransfer
      try {
        const dt = new DataTransfer();
        dt.items.add(files[0]);
        input.files = dt.files;
      } catch (_) {
        // DataTransfer not supported in all browsers — user must click
      }
      label.textContent = '📄 ' + files[0].name;
    }
  });
}());

// ── Diff version selector auto-submit ───────────────────────
(function () {
  // The selects already have onchange="..." inline — no extra JS needed.
  // This block is a placeholder in case additional diff logic is needed.
}());

// ── Register tree — active link scroll into view ─────────────
(function () {
  const active = document.querySelector('.reg-tree .active');
  if (active) {
    active.scrollIntoView({ block: 'nearest' });
  }
}());
