(function () {
    'use strict';

    const DEFAULT_SETTINGS = {
        theme: 'auto',
        preset: 'default'
    };
    let settings = Object.assign({}, DEFAULT_SETTINGS);

    const mediaQuery = typeof window.matchMedia === 'function'
        ? window.matchMedia('(prefers-color-scheme: dark)')
        : null;

    function resolvedTheme() {
        if (settings.theme === 'auto') {
            return mediaQuery && mediaQuery.matches ? 'dark' : 'light';
        }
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
        if (themeToggle) {
            themeToggle.addEventListener('click', () => {
                setTheme(resolvedTheme() === 'dark' ? 'light' : 'dark');
            });
        }

        const presetGroup = document.getElementById('presetGroup');
        if (presetGroup) {
            presetGroup.querySelectorAll('.seg-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    settings.preset = 'default';
                    presetGroup.querySelectorAll('.seg-btn').forEach(item => {
                        item.classList.toggle('selected', item.dataset.preset === 'default');
                    });
                    saveSettings();
                });
            });
        }

        const reset = document.getElementById('settingsReset');
        if (reset) {
            reset.addEventListener('click', () => {
                settings = Object.assign({}, DEFAULT_SETTINGS);
                applyTheme();
                saveSettings();
            });
        }

        if (mediaQuery) {
            const onChange = () => {
                if (settings.theme === 'auto') applyTheme();
            };
            if (typeof mediaQuery.addEventListener === 'function') {
                mediaQuery.addEventListener('change', onChange);
            } else if (typeof mediaQuery.addListener === 'function') {
                mediaQuery.addListener(onChange);
            }
        }

        document.addEventListener('keydown', e => {
            if (e.key === 'Escape') closeDrawer();
        });
    }

    function init() {
        loadSettings();
        applyTheme();
        bindEvents();
        window.SiteUI = {
            get settings() { return settings; },
            setTheme: setTheme
        };
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
