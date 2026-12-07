/**
 * Global Theme Management — Light / Dark / Auto picker.
 * The stored preference is the MODE ('light', 'dark', or 'auto'),
 * not the resolved theme: 'auto' follows the OS preference, live,
 * and is the default when nothing is stored. data-theme-mode on
 * <html> carries the mode (the picker button's icon follows it via
 * CSS); data-theme carries the resolved 'light'/'dark' the styles
 * key on. The inline script in each page's <head> duplicates the
 * load logic on purpose — it must run before this file loads so the
 * theme (and the button icon) never flashes on first paint.
 */

const GLOBAL_THEME_STORAGE_KEY = 'jpl_dev_global_theme';
const THEME_MODES = ['light', 'dark', 'auto'];

// Pure helpers (node-tested): anything unrecognized — including a
// missing value — means Auto, the default.
function normalizeThemeMode(saved) {
    return THEME_MODES.includes(saved) ? saved : 'auto';
}

function resolveThemeMode(mode, systemDark) {
    return mode === 'auto' ? (systemDark ? 'dark' : 'light') : mode;
}

function _systemDark() {
    return !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
}

function _loadThemeMode() {
    try {
        return normalizeThemeMode(localStorage.getItem(GLOBAL_THEME_STORAGE_KEY));
    } catch {
        return 'auto';
    }
}

function _applyThemeMode(mode) {
    document.documentElement.setAttribute('data-theme-mode', mode);
    document.documentElement.setAttribute('data-theme', resolveThemeMode(mode, _systemDark()));
    const picker = document.querySelector('.theme-picker');
    if (!picker) return;
    const label = mode.charAt(0).toUpperCase() + mode.slice(1);
    picker.querySelector('#theme-toggle')?.setAttribute('aria-label', `Theme: ${label}`);
    picker.querySelectorAll('[data-theme-mode]').forEach((item) => {
        item.setAttribute('aria-checked', item.dataset.themeMode === mode ? 'true' : 'false');
    });
}

function _setThemeMode(mode) {
    try {
        localStorage.setItem(GLOBAL_THEME_STORAGE_KEY, mode);
    } catch { /* private mode: the choice still applies to this page */ }
    _applyThemeMode(mode);
}

if (typeof document !== 'undefined') {
    document.addEventListener('DOMContentLoaded', function () {
        _applyThemeMode(_loadThemeMode());

        const picker = document.querySelector('.theme-picker');
        if (picker) {
            const button = picker.querySelector('#theme-toggle');
            const menu = picker.querySelector('.theme-menu');
            const items = [...picker.querySelectorAll('[data-theme-mode]')];
            const closeMenu = (refocus) => {
                menu.hidden = true;
                button.setAttribute('aria-expanded', 'false');
                if (refocus) button.focus();
            };
            const openMenu = () => {
                menu.hidden = false;
                button.setAttribute('aria-expanded', 'true');
            };
            button.addEventListener('click', () => {
                if (menu.hidden) openMenu(); else closeMenu(false);
            });
            items.forEach((item) => {
                item.addEventListener('click', () => {
                    _setThemeMode(item.dataset.themeMode);
                    closeMenu(true);
                });
            });
            picker.addEventListener('keydown', (e) => {
                if (e.key === 'Escape' && !menu.hidden) {
                    e.stopPropagation();
                    closeMenu(true);
                } else if ((e.key === 'ArrowDown' || e.key === 'ArrowUp') && !menu.hidden) {
                    e.preventDefault();
                    const idx = items.indexOf(document.activeElement);
                    const next = e.key === 'ArrowDown'
                        ? items[(idx + 1) % items.length]
                        : items[(idx - 1 + items.length) % items.length];
                    next.focus();
                }
            });
            document.addEventListener('click', (e) => {
                if (!menu.hidden && !picker.contains(e.target)) closeMenu(false);
            });
        }

        // Auto follows the OS live; an explicit Light/Dark pick does not.
        if (window.matchMedia) {
            window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', function () {
                if (_loadThemeMode() === 'auto') _applyThemeMode('auto');
            });
        }
    });
}

// Node-test exports (guarded: browsers never define module).
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { normalizeThemeMode, resolveThemeMode };
}
