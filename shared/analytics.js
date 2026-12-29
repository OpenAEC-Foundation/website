/* Vrijwillige bezoekersstatistieken: Basic Consent Mode, geen tag zonder toestemming.
 * Enhanced Measurement moet ook in de GA4-webstream uit staan: alleen onze
 * opgeschoonde page_view-events worden verstuurd, geen formulieren/zoekopdrachten.
 * https://developers.google.com/tag-platform/security/concepts/consent-mode
 * https://developers.google.com/analytics/devguides/collection/ga4/views
 */
(function (global) {
    'use strict';
    var sites = [{"hostname":"open-aec.com","measurementId":"G-F0SL23KPYG","siteName":"OpenAEC","publicPaths":true},{"hostname":"open-calc-studio.open-aec.com","measurementId":"G-JYYSL31SP3","siteName":"Open Calc Studio","publicPaths":false},{"hostname":"open-energy-studio.open-aec.com","measurementId":"G-LVNNXLYVRE","siteName":"Open Energy Studio","publicPaths":false},{"hostname":"open-safety-studio.open-aec.com","measurementId":"G-N5RD53RZC6","siteName":"Open Safety Studio","publicPaths":false},{"hostname":"open-pdf-studio.open-aec.com","measurementId":"G-8EC0532L3Y","siteName":"Open PDF Studio","publicPaths":false},{"hostname":"pile-plan-studio.open-aec.com","measurementId":"G-PZREN5RHXL","siteName":"Open Pile Plan Studio","publicPaths":false},{"hostname":"open-geotechniek-studio.open-aec.com","measurementId":"G-R5YRR0BJDH","siteName":"Open Geotechniek Studio","publicPaths":false},{"hostname":"www.opencadstudio.com","measurementId":"G-R1BC55C597","siteName":"Open CAD Studio","publicPaths":true},{"hostname":"open-3d-viewer.open-aec.com","measurementId":"G-X5V42XQQGT","siteName":"Open 3D Viewer","publicPaths":false},{"hostname":"open-planner-studio.open-aec.com","measurementId":"G-NFY8J768D0","siteName":"Open Planner Studio","publicPaths":false},{"hostname":"open-calculations-studio.open-aec.com","measurementId":"G-RWP33R2L3P","siteName":"Open CalcSheet Studio","publicPaths":false},{"hostname":"open-heatloss-studio.open-aec.com","measurementId":"G-CQ1ZE1ZY6B","siteName":"Open Heatloss Studio","publicPaths":false},{"hostname":"open-books.open-aec.com","measurementId":"G-4DPGVSXBRN","siteName":"Open Books Studio","publicPaths":false},{"hostname":"monty-ifc-viewer.open-aec.com","measurementId":"G-P5NJB2GLK3","siteName":"Monty IFC Viewer","publicPaths":false},{"hostname":"open-field-studio.open-aec.com","measurementId":"G-K4HZJS2HWQ","siteName":"Open Field Studio","publicPaths":false},{"hostname":"ifccad-explorer.open-aec.com","measurementId":"G-B686L3E8V0","siteName":"IFCCAD Explorer","publicPaths":false},{"hostname":"open-feedback-studio.open-aec.com","measurementId":"G-RGW1KSKR03","siteName":"Open Feedback Studio","publicPaths":false},{"hostname":"y-app.impertio.app","measurementId":"G-094583J40R","siteName":"Y-app","publicPaths":false}];
    var config = sites.find(function (site) { return site.hostname === global.location.hostname; });
    if (!config) return;
    if (global.OpenAECStatistics || global.top !== global.self ||
        global.location.protocol !== 'https:' || global.location.hostname !== config.hostname ||
        global.location.port || !/^G-[A-Z0-9]+$/.test(config.measurementId)) return;

    var storageKey = 'openaec_statistics_consent_v1';
    var choice = readChoice();
    var loaded = false;
    var lastPage = null;
    var scheduled = false;
    var panel;
    var settingsButton;
    // [titel, uitleg, toestaan, weigeren, knop om de keuze te wijzigen, dezelfde knop in de footer]
    var texts = {
        nl: ['Mogen we je bezoek tellen?', 'Met jouw toestemming tellen we bezoeken met Google Analytics. Dat plaatst cookies en stuurt technische bezoekgegevens naar Google, geen zoektermen, formulieren of documentnamen. Wijzigen kan altijd via {knop}.', 'Toestaan', 'Weigeren', 'Statistieken', 'Cookie-instellingen'],
        en: ['May we count your visit?', 'With your permission, we count visits with Google Analytics. This sets cookies and sends technical visit data to Google, but no search terms, form content or document names. You can change your choice at any time using {knop}.', 'Allow', 'Decline', 'Statistics', 'Cookie settings'],
        fr: ['Pouvons-nous compter votre visite ?', 'Avec votre accord, nous comptons les visites avec Google Analytics. Cela dépose des cookies et envoie des données techniques de visite à Google, mais aucun terme de recherche, contenu de formulaire ni nom de document. Vous pouvez modifier votre choix à tout moment via {knop}.', 'Autoriser', 'Refuser', 'Statistiques', 'Paramètres des cookies'],
        tr: ['Ziyaretinizi sayabilir miyiz?', 'İzninizle ziyaretleri Google Analytics ile sayıyoruz. Bu işlem çerez yerleştirir ve Google\'a teknik ziyaret verileri gönderir; arama terimleri, form içerikleri veya belge adları gönderilmez. Seçiminizi istediğiniz zaman {knop} üzerinden değiştirebilirsiniz.', 'İzin ver', 'Reddet', 'İstatistikler', 'Çerez ayarları'],
        es: ['¿Podemos contar tu visita?', 'Con tu permiso, contamos las visitas con Google Analytics. Esto instala cookies y envía datos técnicos de la visita a Google, pero no términos de búsqueda, formularios ni nombres de documentos. Puedes cambiar tu elección en cualquier momento en {knop}.', 'Permitir', 'Rechazar', 'Estadísticas', 'Configuración de cookies'],
        de: ['Dürfen wir Ihren Besuch zählen?', 'Mit Ihrer Zustimmung zählen wir Besuche mit Google Analytics. Dabei werden Cookies gesetzt und technische Besuchsdaten an Google gesendet, aber keine Suchbegriffe, Formularinhalte oder Dokumentnamen. Sie können Ihre Wahl jederzeit über {knop} ändern.', 'Erlauben', 'Ablehnen', 'Statistik', 'Cookie-Einstellungen']
    };
    var disableKey = 'ga-disable-' + config.measurementId;
    global[disableKey] = choice !== 'granted';

    function readChoice() {
        try { return global.localStorage.getItem(storageKey); }
        catch (_) { return null; }
    }

    function safeLocation() {
        return global.location.origin + (config.publicPaths ? global.location.pathname : '/');
    }

    function safeReferrer() {
        try { return document.referrer ? new URL(document.referrer).origin + '/' : ''; }
        catch (_) { return ''; }
    }

    function command() { global.dataLayer.push(arguments); }

    function pageView() {
        if (choice !== 'granted' || !loaded || global[disableKey]) return;
        var page = safeLocation();
        if (lastPage === page) return;
        lastPage = page;
        command('event', 'page_view', {
            send_to: config.measurementId,
            page_location: page,
            page_title: config.siteName,
            page_referrer: safeReferrer()
        });
    }

    function schedulePageView() {
        if (scheduled) return;
        scheduled = true;
        global.setTimeout(function () { scheduled = false; pageView(); }, 0);
    }

    function enable() {
        global[disableKey] = false;
        if (loaded) { pageView(); return; }
        loaded = true;
        global.dataLayer = global.dataLayer || [];
        global.gtag = command;
        command('consent', 'default', {
            analytics_storage: 'denied', ad_storage: 'denied',
            ad_user_data: 'denied', ad_personalization: 'denied'
        });
        command('consent', 'update', {
            analytics_storage: 'granted', ad_storage: 'denied',
            ad_user_data: 'denied', ad_personalization: 'denied'
        });
        command('js', new Date());
        command('set', 'ads_data_redaction', true);
        command('set', 'url_passthrough', false);
        command('config', config.measurementId, {
            send_page_view: false,
            allow_google_signals: false,
            allow_ad_personalization_signals: false,
            page_location: safeLocation(),
            page_title: config.siteName,
            page_referrer: safeReferrer(),
            // Geen campagnewaarden uit querystrings overnemen.
            campaign_id: '(not set)', campaign_name: '(not set)', campaign_source: '(direct)',
            campaign_medium: '(none)', campaign_term: '(not set)', campaign_content: '(not set)',
            cookie_domain: config.hostname,
            cookie_flags: 'SameSite=Lax;Secure',
            cookie_expires: 60 * 60 * 24 * 180
        });
        var tag = document.createElement('script');
        tag.id = 'openaec-google-tag';
        tag.async = true;
        tag.referrerPolicy = 'no-referrer';
        tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + config.measurementId;
        document.head.appendChild(tag);
        pageView();
    }

    function clearCookies() {
        document.cookie.split(';').forEach(function (entry) {
            var name = entry.split('=')[0].trim();
            if (name !== '_ga' && name.indexOf('_ga_') !== 0) return;
            ['', '; domain=' + config.hostname, '; domain=.' + config.hostname].forEach(function (domain) {
                document.cookie = name + '=; Max-Age=0; path=/' + domain + '; SameSite=Lax; Secure';
            });
        });
    }

    function showPanel(open) {
        panel.hidden = !open;
        settingsButton.hidden = open;
        settingsButton.setAttribute('aria-expanded', String(open));
    }

    function translate() {
        var lang = (document.documentElement.lang || 'en').slice(0, 2).toLowerCase();
        var text = texts[lang] || texts.en;
        // De uitleg noemt de knop zoals die op deze pagina heet.
        var label = text[settingsButton.className ? 5 : 4];
        settingsButton.textContent = label;
        ['analytics-title', 'analytics-text', 'analytics-accept', 'analytics-deny'].forEach(function (id, i) {
            document.getElementById(id).textContent = text[i].replace('{knop}', label);
        });
        panel.lang = settingsButton.lang = texts[lang] ? lang : 'en';
    }

    function choose(value, persist) {
        var wasLoaded = loaded;
        choice = value;
        // De officiële opt-out-vlag staat vóór verdere tag-/consentcommando's.
        global[disableKey] = value !== 'granted';
        if (persist !== false) {
            try { global.localStorage.setItem(storageKey, value); } catch (_) { /* Keuze geldt voor deze pagina. */ }
        }
        showPanel(false);
        if (value === 'granted') enable();
        else {
            clearCookies();
            if (wasLoaded) {
                // Geen denied-consentping: stop de geladen tag en laad zonder tag opnieuw.
                var tag = document.getElementById('openaec-google-tag');
                if (tag) tag.remove();
                global.location.reload();
            }
        }
    }

    function init() {
        var style = document.createElement('style');
        // Vaste kleuren: webapps gebruiken dezelfde variabelenamen met andere waarden.
        style.textContent = '#analytics-consent,#analytics-settings{position:fixed;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));' +
            'box-sizing:border-box;border:1px solid #efe4d3;background:#fff;color:#1c1917;font:400 13px/1.45 Inter,system-ui,sans-serif}' +
            '#analytics-consent{z-index:10020;width:min(340px,calc(100vw - 24px));max-height:calc(100vh - 24px);overflow:auto;padding:16px;border-radius:12px;box-shadow:0 4px 20px rgba(28,25,23,.14)}' +
            '#analytics-consent[hidden],#analytics-settings[hidden]{display:none}' +
            '#analytics-consent h2{font:700 16px/1.25 "Space Grotesk",Inter,system-ui,sans-serif;letter-spacing:0;color:inherit;text-align:left;margin:0 0 6px}' +
            '#analytics-consent p{font:inherit;color:inherit;text-align:left;margin:0 0 12px}' +
            // Beide knoppen even zwaar: weigeren is net zo makkelijk als toestaan.
            '#analytics-consent .analytics-actions{display:grid;grid-template-columns:1fr 1fr;gap:8px}' +
            '#analytics-consent button{font:600 14px/1.2 Inter,system-ui,sans-serif;cursor:pointer;min-height:40px;padding:8px 12px;border:1.5px solid currentColor;border-radius:999px;background:transparent;color:inherit}' +
            '#analytics-settings{z-index:10019;cursor:pointer;font-size:12px;padding:6px 12px;border-radius:999px}' +
            '#analytics-consent button:hover,#analytics-settings:hover{background:#faf4ea}' +
            '#analytics-settings.in-footer{position:static;margin-right:auto;padding:6px 0;border:0;background:none;color:inherit;text-decoration:underline;text-underline-offset:3px}' +
            '#analytics-settings.in-footer:hover{background:none;color:#ffb547}' +
            '#analytics-consent button:focus-visible,#analytics-settings:focus-visible{outline:3px solid #f08c0a;outline-offset:2px}' +
            '@media print{#analytics-consent,#analytics-settings{display:none}}';
        document.head.appendChild(style);
        panel = document.createElement('section');
        panel.id = 'analytics-consent';
        panel.setAttribute('aria-labelledby', 'analytics-title');
        panel.innerHTML = '<h2 id="analytics-title"></h2><p id="analytics-text"></p>' +
            '<div class="analytics-actions"><button type="button" id="analytics-accept"></button>' +
            '<button type="button" id="analytics-deny"></button></div>';
        settingsButton = document.createElement('button');
        settingsButton.id = 'analytics-settings';
        settingsButton.type = 'button';
        settingsButton.setAttribute('aria-controls', panel.id);
        settingsButton.onclick = function () {
            showPanel(true);
            document.getElementById('analytics-accept').focus();
        };
        document.body.appendChild(panel);
        // Op de website staat de knop als link in de footer: zwevend dekte hij op een telefoon de tekst af.
        // Webapps hebben die footer niet en houden de zwevende knop.
        var footerSocials = document.querySelector('.site-footer .footer-socials, .homepage-footer .footer-socials');
        if (footerSocials) {
            settingsButton.className = 'in-footer';
            footerSocials.parentNode.insertBefore(settingsButton, footerSocials);
        } else document.body.appendChild(settingsButton);
        showPanel(choice !== 'granted' && choice !== 'denied');
        translate();
        // De taalwissel van de site past alleen het lang-attribuut aan.
        new MutationObserver(translate).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
        document.getElementById('analytics-accept').onclick = function () { choose('granted'); };
        document.getElementById('analytics-deny').onclick = function () { choose('denied'); };
        if (choice === 'granted') enable();
    }

    global.OpenAECStatistics = { open: function () {
        if (panel) showPanel(true);
    } };
    ['pushState', 'replaceState'].forEach(function (method) {
        var original = global.history[method];
        global.history[method] = function () {
            var result = original.apply(this, arguments);
            schedulePageView();
            return result;
        };
    });
    global.addEventListener('hashchange', schedulePageView);
    global.addEventListener('popstate', schedulePageView);
    global.addEventListener('storage', function (event) {
        if (panel && event.key === storageKey && event.newValue !== choice) {
            choose(event.newValue === 'granted' ? 'granted' : 'denied', false);
        }
    });
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true });
    else init();
})(window);
