// Tutorial: de OpenAEC Desktop App. Schrijfregels: .claude/skills/tutorial-maken/SKILL.md
// **woord** = belangrijk woord, [[Knop]] = knoptekst die letterlijk in het scherm moet staan (scripts/check-tutorials.cjs controleert dat).
const APP = '/tutorial-apps/openaec-desktop/';
const app = (staat) => ({ id: 'app', url: `${APP}index.html#staat=${staat}`, x: 20, y: 16, w: 960, h: 628 });
const verkenner = { id: 'verkenner', url: '/tutorial-apps/vensters/verkenner.html', x: 90, y: 70, w: 820, h: 480 };

module.exports = {
  id: 'openaec-desktop',
  app: 'OpenAEC Desktop App',
  repo: 'OpenAEC-Foundation/openaec-cloud-desktop',
  productpagina: '/openaec-cloud/',
  poster: 4,
  // Bouwen vanuit de broncode van de laatste release (scripts/build-tutorial-app.js).
  bouw: {
    paginas: ['index.html', 'versturen.html'],
    weglaten: ['tools', 'status.html', 'delen.html'],
    // Teksten buiten de schermen om (het menu van de Verkenner): ze moeten nog in de broncode staan.
    controleer: [{ bestand: 'crates/openaec-shellmenu/src/logica.rs', bevat: ['"Versturen met OpenAEC"'] }, { bestand: 'src-tauri/src/navigatie.rs', bevat: ['OpenAEC Cloud'] }],
  },
  titel: ['Bestanden synchroniseren en versturen', 'Sync and send files'],
  kort: ['Koppel je **SuperCloud** aan je **computer**.', 'Connect your **SuperCloud** to your **computer**.'],
  omschrijving: [
    'Installeer de OpenAEC Desktop App, log in op je SuperCloud, synchroniseer je projecten en verstuur bestanden met rechtsklik. Zeven korte stappen in de echte app.',
    'Install the OpenAEC Desktop App, log in to your SuperCloud, sync your projects and send files with a right click. Seven short steps in the real app.',
  ],
  stappen: [
    {
      titel: ['Installeer de app', 'Install the app'],
      tekst: ['**Download** de app en **open** het bestand. Klik door tot [[Finish]].', '**Download** the app and **open** the file. Click through to [[Finish]].'],
      download: true,
      vensters: [{ id: 'setup', url: `/tutorial-apps/vensters/installatie.html#app=${encodeURIComponent('OpenAEC Desktop App')}`, x: 230, y: 130, w: 540, h: 380 }],
      acties: [{ klik: 'Next >', in: 'setup' }, { klik: 'Install', in: 'setup' }, { klik: 'Finish', in: 'setup' }],
    },
    {
      titel: ['Log in', 'Log in'],
      tekst: [
        'Vul de **link van je SuperCloud** in. Klik op [[Inloggen met OpenAEC-account]] en gebruik je **eigen account**.',
        'Enter the **link to your SuperCloud**. Click [[Inloggen met OpenAEC-account]] (log in) and use your **own account**.',
      ],
      beeldNa: 1, // schermafbeelding na zoveel acties (standaard: het eind)
      vensters: [app('uit')],
      acties: [
        { typ: 'https://jouwbedrijf.cloud.open-aec.eu', op: 'Adres van je omgeving', in: 'app' },
        { klik: 'Inloggen met OpenAEC-account', in: 'app' },
        { open: { id: 'browser', url: '/tutorial-apps/vensters/browser.html', x: 250, y: 90, w: 500, h: 470 } },
        { typ: 'sam@jouwbedrijf.nl', op: 'E-mailadres', in: 'browser' },
        { klik: 'Inloggen', in: 'browser' },
        { sluit: 'browser' },
        { roep: '__loginKlaar', in: 'app' },
        { wacht: 'Eén map voor al je ruimtes', in: 'app' },
      ],
    },
    {
      titel: ['Kies je map', 'Choose your folder'],
      tekst: ['Klik op [[Instellen]]. Je krijgt **één map** voor al je projecten.', 'Click [[Instellen]] (set up). You get **one folder** for all your projects.'],
      vensters: [app('in')],
      acties: [{ klik: 'Instellen', in: 'app' }, { wacht: 'Openen in Verkenner', in: 'app' }],
    },
    {
      titel: ['Synchroniseer een project', 'Sync a project'],
      tekst: [
        'Ga naar [[Ruimtes]], kies je **project** en klik op [[In de hoofdmap synchroniseren]].',
        'Go to [[Ruimtes]] (spaces), pick your **project** and click [[In de hoofdmap synchroniseren]] (sync).',
      ],
      vensters: [app('map')],
      acties: [
        { klik: 'Ruimtes', in: 'app' },
        { klik: 'Woonhuis De Linde', in: 'app' },
        { klik: 'In de hoofdmap synchroniseren', in: 'app' },
        { klik: 'Overzicht', in: 'app' },
        { wacht: 'Laatste synchronisatie', in: 'app' },
      ],
    },
    {
      titel: ['Controleer je map', 'Check your folder'],
      tekst: [
        'Staat er **Bijgewerkt**? Klik op [[Openen in Verkenner]]. **Let op:** zonder een gesynchroniseerde map op je computer werkt **delen** niet.',
        'Does it say **Bijgewerkt** (up to date)? Click [[Openen in Verkenner]] (open folder). Without a synced folder on your computer, **sharing** does **not work**.',
      ],
      beeldNa: 1,
      vensters: [app('sync')],
      acties: [
        { wijs: 'Woonhuis De Linde', in: 'app', lang: true },
        { klik: 'Openen in Verkenner', nummer: 2, in: 'app' }, // de eerste is die van de hoofdmap
        { open: verkenner },
        { wacht: 'Bijgewerkt', in: 'verkenner' },
      ],
    },
    {
      titel: ['Werk in je eigen map', 'Work in your own folder'],
      tekst: [
        'Open [[OpenAEC Cloud]] in de **Verkenner**. Zet er een bestand in. **Groen vinkje** = het staat in de SuperCloud.',
        'Open [[OpenAEC Cloud]] in **File Explorer**. Put a file in it. **Green tick** = it is in the SuperCloud.',
      ],
      vensters: [verkenner],
      acties: [{ wijs: 'OpenAEC Cloud', in: 'verkenner' }, { roep: 'nieuw', met: ['Gevelaanzicht noord.pdf'], in: 'verkenner' }, { wijs: 'Gevelaanzicht noord.pdf', in: 'verkenner', lang: true }],
    },
    {
      titel: ['Verstuur een bestand', 'Send a file'],
      tekst: [
        '**Rechtsklik** op een bestand. Kies **OpenAEC** en dan [[Versturen met OpenAEC]]. Klik op [[Versturen]] en [[Kopiëren]]: je **link** is klaar.',
        '**Right-click** a file. Choose **OpenAEC**, then [[Versturen met OpenAEC]]. Click [[Versturen]] (send) and [[Kopiëren]] (copy): your **link** is ready.',
      ],
      beeldNa: 2,
      vensters: [verkenner],
      acties: [
        { rechtsklik: 'Plattegrond begane grond.pdf', in: 'verkenner' },
        { klik: 'OpenAEC', in: 'verkenner' },
        { klik: 'Versturen met OpenAEC', in: 'verkenner' },
        { open: { id: 'versturen', url: `${APP}versturen.html`, x: 250, y: 20, w: 520, h: 620 } },
        { typ: 'klant@voorbeeld.nl', op: 'Ontvangers', in: 'versturen' },
        { klik: 'Versturen', in: 'versturen', knop: 'primair' },
        { wacht: 'Gemaild naar', in: 'versturen' },
        { klik: 'Kopiëren', in: 'versturen' },
      ],
    },
  ],
};
