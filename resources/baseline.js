(function () {
    document.documentElement.classList.add('js-enabled');

    const themeToggle = document.getElementById('theme-toggle');
    if (!themeToggle) return;

    // Helper to apply theme
    const applyTheme = function (v) {
        if (v === 'light' || v === 'dark') {
            document.documentElement.dataset.theme = v;
        } else {
            delete document.documentElement.dataset.theme;
        }
    };

    // Determine initial theme
    let theme;
    try {
        theme = localStorage.getItem('pow-theme');
    } catch (e) { }
    if (!theme) {
        theme = window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    applyTheme(theme);

    // Create button
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.id = 'theme-toggle-btn';
    btn.textContent = theme === 'dark' ? 'Dark' : 'Light';
    btn.className = theme === 'dark' ? 'theme-is-dark' : 'theme-is-light';
    themeToggle.appendChild(btn);

    // Toggle logic
    btn.addEventListener('click', function () {
        theme = theme === 'dark' ? 'light' : 'dark';
        applyTheme(theme);
        btn.textContent = theme === 'dark' ? 'Dark' : 'Light';
        btn.className = theme === 'dark' ? 'theme-is-dark' : 'theme-is-light';
        try { localStorage.setItem('pow-theme', theme); } catch (e) { }
    });
}());  