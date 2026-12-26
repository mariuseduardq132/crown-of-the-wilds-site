// Build a local, reviewed draft only; nothing is sent by this script.
const form = document.getElementById('report-form');
const field = id => document.getElementById(id);
const preview = field('report-preview');
const status = field('report-status');
const link = field('open-report');
const text = id => field(id).value.trim();
function invalidate() {
  if (!preview.hidden) {
    preview.hidden = true;
    link.removeAttribute('href');
    status.textContent = 'Raport modificat. Pregătește din nou ciorna.';
  }
}
form.addEventListener('input', invalidate);
form.addEventListener('change', invalidate);
form.addEventListener('submit', event => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const summary = text('report-summary');
  const details = text('report-details');
  if (!summary || !details) {
    status.textContent = 'Completează titlul și descrierea.';
    (!summary ? field('report-summary') : field('report-details')).focus();
    return;
  }
  const title = `[${text('report-type')}] ${summary}`;
  const body = `## Versiune și platformă\n- Versiune: ${text('report-version') || 'Nespecificată'}\n- Platformă: ${text('report-platform')}\n\n## Descriere\n${details}\n\n## Pași de reproducere\n${text('report-steps') || 'Nespecificați'}`;
  const destination = new URL('https://github.com/mariuseduardq132/Crown-of-the-Wilds/issues/new');
  destination.searchParams.set('title', title);
  destination.searchParams.set('body', body);
  if (destination.href.length > 7000) {
    status.textContent = 'Textul este prea lung pentru o ciornă în link. Scurtează-l sau adaugă detaliile direct pe GitHub.';
    return;
  }
  field('preview-summary').textContent = title;
  field('preview-body').textContent = body;
  link.href = destination.href;
  preview.hidden = false;
  status.textContent = 'Ciorna locală este gata. Nu a fost trimis niciun raport.';
});
