// Live example on the API page: look up a name and fetch its size.
const base = new URL('v1/', window.location.href);
document.getElementById('base').textContent = base.href;

const form = document.getElementById('try');
const answer = document.getElementById('answer');
const steps = document.getElementById('steps');
const squash = (text) => text.toLowerCase().replace(/\s+/g, '');
let index = null;

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const wanted = squash(document.getElementById('name').value);
  answer.textContent = '';
  try {
    steps.textContent = 'Zoekindex ophalen…';
    index ??= await (await fetch(new URL('nl/search.json', base))).json();
    const hit = index.find((s) => [s.name, ...s.aliases].some((n) => squash(n) === wanted));
    if (!hit) {
      steps.textContent = 'Geen maat met die naam. Probeer bijvoorbeeld IPE 200, K50/30/3.2 of Ø 12.';
      return;
    }
    const url = new URL(hit.url, base);
    steps.textContent = `Gevonden: ${hit.name}. Opgehaald van ${url.href}`;
    answer.textContent = JSON.stringify(await (await fetch(url)).json(), null, 2);
  } catch {
    steps.textContent = 'Ophalen mislukt. Controleer je verbinding en probeer het opnieuw.';
  }
});
form.requestSubmit();
