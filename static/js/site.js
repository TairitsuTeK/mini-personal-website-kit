(function () {
    'use strict';

    const DEFAULT_SETTINGS = { theme: 'auto', preset: 'default' };
    let settings = Object.assign({}, DEFAULT_SETTINGS);
    const mediaQuery = typeof window.matchMedia === 'function'
        ? window.matchMedia('(prefers-color-scheme: dark)') : null;

    function resolvedTheme() {
        if (settings.theme === 'auto') return mediaQuery && mediaQuery.matches ? 'dark' : 'light';
        return settings.theme === 'dark' ? 'dark' : 'light';
    }

    function applyTheme() {
        const dark = resolvedTheme() === 'dark';
        document.documentElement.classList.toggle('dark-mode', dark);
        document.body.classList.toggle('dark-mode', dark);
        const icon = document.getElementById('themeIcon');
        if (icon) icon.className = dark ? 'fas fa-sun' : 'fas fa-moon';
        const meta = document.getElementById('themeColorMeta');
        if (meta) meta.setAttribute('content', dark ? '#14131f' : '#f4f4f9');
        document.querySelectorAll('#themeGroup .seg-btn').forEach(btn => {
            btn.classList.toggle('selected', btn.dataset.theme === settings.theme);
        });
    }

    function saveSettings() {
        try {
            localStorage.setItem('site-settings', JSON.stringify(settings));
            localStorage.setItem('theme', resolvedTheme());
        } catch (e) { }
    }

    function setTheme(theme) {
        settings.theme = ['auto', 'light', 'dark'].includes(theme) ? theme : 'auto';
        applyTheme();
        saveSettings();
    }

    function loadSettings() {
        try {
            const raw = localStorage.getItem('site-settings');
            if (raw) {
                const stored = JSON.parse(raw);
                if (stored && ['auto', 'light', 'dark'].includes(stored.theme)) {
                    settings.theme = stored.theme;
                }
            } else {
                const shared = localStorage.getItem('theme');
                if (shared === 'light' || shared === 'dark') settings.theme = shared;
            }
        } catch (e) { }
        settings.preset = 'default';
    }

    function switchSection(id) {
        document.querySelectorAll('.nav-pill[data-section]').forEach(pill => {
            pill.classList.toggle('active', pill.dataset.section === id);
        });
        document.querySelectorAll('.content-section').forEach(section => {
            section.classList.remove('active');
        });
        const target = document.getElementById(`section-${id}`);
        if (target) {
            target.classList.add('active');
            window.scrollTo({ top: 0, behavior: 'smooth' });
        }
    }

    function applyLocationHash() {
        const hash = location.hash;
        if (!hash) return;
        if (hash === '#cards') {
            const cards = document.getElementById('cards');
            if (cards) cards.scrollIntoView({ behavior: 'smooth', block: 'start' });
        } else if (hash.startsWith('#section-')) {
            switchSection(hash.slice('#section-'.length));
        }
    }

    function bindSections() {
        document.querySelectorAll('.nav-pill[data-section]').forEach(pill => {
            pill.addEventListener('click', () => switchSection(pill.dataset.section));
        });
        window.addEventListener('hashchange', applyLocationHash);
        applyLocationHash();
    }

    function initGenericSettings() {
        const cfg = window.SITE_MODULES && window.SITE_MODULES.settings;
        if (!cfg || !Array.isArray(cfg.groups)) return;
        const items = [];
        cfg.groups.forEach(group => (group.items || []).forEach(item => {
            if (item && item.generic) items.push(item);
        }));
        if (!items.length) return;
        let stored = {};
        try { stored = JSON.parse(localStorage.getItem('site-module-settings') || '{}') || {}; } catch (e) { }
        const valueOf = item => Object.prototype.hasOwnProperty.call(stored, item.key) ? stored[item.key] : item.default;
        function apply() {
            items.forEach(item => {
                const value = valueOf(item);
                const effect = item.effect || {};
                if (item.type === 'toggle') {
                    const on = !!value;
                    const cls = effect.type === 'body_class' && effect.value ? effect.value : 'setting-' + item.key;
                    document.body.classList.toggle(cls, on);
                    const input = document.getElementById(item.id);
                    if (input) input.checked = on;
                } else if (item.type === 'segmented') {
                    document.documentElement.style.setProperty('--setting-' + item.key, value);
                    document.querySelectorAll(`#${item.id} .seg-btn`).forEach(btn => {
                        btn.classList.toggle('selected', btn.dataset.settingValue === String(value));
                    });
                } else if (item.type === 'slider') {
                    const unit = effect.unit || '';
                    document.documentElement.style.setProperty('--setting-' + item.key, value + unit);
                    const input = document.getElementById(item.id);
                    if (input) input.value = value;
                    const label = document.getElementById(item.value_id);
                    if (label) label.textContent = value + (item.value_suffix || unit);
                }
            });
        }
        function update(key, value) {
            stored[key] = value;
            try { localStorage.setItem('site-module-settings', JSON.stringify(stored)); } catch (e) { }
            apply();
        }
        items.forEach(item => {
            if (item.type === 'toggle') {
                const input = document.getElementById(item.id);
                if (input) input.addEventListener('change', () => update(item.key, input.checked));
            } else if (item.type === 'segmented') {
                document.querySelectorAll(`#${item.id} .seg-btn`).forEach(btn => {
                    btn.dataset.settingValue = btn.dataset[item.data_attr];
                    btn.addEventListener('click', () => update(item.key, btn.dataset[item.data_attr]));
                });
            } else if (item.type === 'slider') {
                const input = document.getElementById(item.id);
                if (input) input.addEventListener('input', () => update(item.key, Number(input.value)));
            }
        });
        apply();
    }

    function bindEvents() {
        const overlay = document.getElementById('settingsOverlay');
        const drawer = document.getElementById('settingsDrawer');
        const openBtn = document.getElementById('settingsBtn');
        const openDrawer = () => {
            if (overlay) overlay.classList.add('open');
            if (drawer) drawer.classList.add('open');
        };
        const closeDrawer = () => {
            if (overlay) overlay.classList.remove('open');
            if (drawer) drawer.classList.remove('open');
        };
        if (openBtn) openBtn.addEventListener('click', openDrawer);
        ['settingsClose', 'settingsDone', 'settingsOverlay'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.addEventListener('click', closeDrawer);
        });
        document.querySelectorAll('#themeGroup .seg-btn').forEach(btn => {
            btn.addEventListener('click', () => setTheme(btn.dataset.theme));
        });
        const themeToggle = document.getElementById('themeToggle');
        if (themeToggle) themeToggle.addEventListener('click', () => {
            setTheme(resolvedTheme() === 'dark' ? 'light' : 'dark');
        });
        const presetGroup = document.getElementById('presetGroup');
        if (presetGroup) presetGroup.querySelectorAll('.seg-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                settings.preset = 'default';
                presetGroup.querySelectorAll('.seg-btn').forEach(item => {
                    item.classList.toggle('selected', item.dataset.preset === 'default');
                });
                saveSettings();
            });
        });
        const reset = document.getElementById('settingsReset');
        if (reset) reset.addEventListener('click', () => {
            settings = Object.assign({}, DEFAULT_SETTINGS);
            applyTheme();
            saveSettings();
        });
        if (mediaQuery) {
            const onChange = () => { if (settings.theme === 'auto') applyTheme(); };
            if (typeof mediaQuery.addEventListener === 'function') mediaQuery.addEventListener('change', onChange);
            else if (typeof mediaQuery.addListener === 'function') mediaQuery.addListener(onChange);
        }
        document.addEventListener('keydown', e => { if (e.key === 'Escape') closeDrawer(); });
    }

    function init() {
        loadSettings();
        applyTheme();
        bindEvents();
        bindSections();
        initGenericSettings();
        window.SiteUI = {
            get settings() { return settings; },
            setTheme: setTheme,
            switchSection: switchSection
        };
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();

