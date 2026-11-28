// Scroll motion for the K. Allure site. Content is fully visible without this
// script; it only hides things (via the .motion class) when it can reveal them.
(function () {
    var root = document.documentElement;
    var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var nav = document.querySelector('.site-nav');
    var progress = document.querySelector('.scroll-progress');

    // ---- Reveal-on-enter (headings, photos, price rows) ----
    if (!reduceMotion && 'IntersectionObserver' in window) {
        root.classList.add('motion');

        document.querySelectorAll('.menu-group').forEach(function (group) {
            group.querySelectorAll('li').forEach(function (li, i) { li.style.setProperty('--i', i); });
        });

        var observer = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) {
                    entry.target.classList.add('is-in');
                    observer.unobserve(entry.target);
                }
            });
        }, { rootMargin: '0px 0px -12% 0px' });

        document.querySelectorAll('.reveal-heading, .reveal-fade, .reveal-image, .menu-group')
            .forEach(function (el) { observer.observe(el); });
    }

    // ---- Featured review: split into words so they can fill as you scroll ----
    var quote = document.querySelector('.review-lead blockquote');
    var words = [];
    if (quote && !reduceMotion) {
        quote.innerHTML = quote.textContent.trim().split(/\s+/).map(function (w) {
            return '<span class="word">' + w.replace(/</g, '&lt;') + '</span>';
        }).join(' ');
        words = Array.prototype.slice.call(quote.querySelectorAll('.word'));
    }

    var hero = document.querySelector('.hero');
    var heroCopy = document.querySelector('.hero-copy');
    var medallion = document.querySelector('.medallion');
    var orbit = document.querySelector('.ring-orbit');
    var voucher = document.querySelector('.voucher-card');

    function clamp(v, min, max) { return Math.min(max, Math.max(min, v)); }

    function update() {
        var y = window.scrollY;
        var vh = window.innerHeight;
        var docH = root.scrollHeight - vh;

        if (progress) progress.style.setProperty('--progress', docH > 0 ? y / docH : 0);
        if (nav) nav.classList.toggle('is-scrolled', y > 60);
        if (reduceMotion) return;

        // Hero: headline drifts up and fades, badge sinks gently, gold orb travels the ring
        if (hero && y < hero.offsetHeight) {
            var h = hero.offsetHeight;
            if (heroCopy) {
                heroCopy.style.transform = 'translateY(' + (y * -0.18) + 'px)';
                heroCopy.style.opacity = clamp(1 - y / (h * 0.75), 0, 1);
            }
            if (medallion) medallion.style.transform = 'translateY(' + (y * 0.12) + 'px) scale(' + (1 - y / h * 0.06) + ')';
        }
        if (orbit) orbit.setAttribute('transform', 'rotate(' + (y * 0.12) + ' 100 100)');

        // Review words fill from faint to oxblood while the quote crosses the screen
        if (words.length) {
            var r = quote.getBoundingClientRect();
            var p = clamp((vh * 0.85 - r.top) / (vh * 0.5), 0, 1);
            var lit = p * words.length;
            for (var i = 0; i < words.length; i++) {
                words[i].style.setProperty('--fill', clamp(lit - i, 0, 1));
            }
        }

        // Gift voucher straightens as it scrolls into the middle of the screen
        if (voucher) {
            var v = voucher.getBoundingClientRect();
            var t = clamp((v.top + v.height / 2 - vh / 2) / (vh / 2), 0, 1);
            voucher.style.setProperty('--tilt', (-3 - 9 * t) + 'deg');
        }
    }

    // Muted loop videos play only while on screen, and never for reduced-motion visitors
    if (!reduceMotion && 'IntersectionObserver' in window) {
        var videoObserver = new IntersectionObserver(function (entries) {
            entries.forEach(function (entry) {
                if (entry.isIntersecting) entry.target.play().catch(function () {});
                else entry.target.pause();
            });
        });
        document.querySelectorAll('video[data-autoplay]').forEach(function (v) { videoObserver.observe(v); });
    }

    // Close the mobile menu after a link is chosen
    var mobileMenu = document.querySelector('.nav-mobile');
    if (mobileMenu) {
        mobileMenu.addEventListener('click', function (e) {
            if (e.target.closest('a')) mobileMenu.removeAttribute('open');
        });
    }

    // Homepage badge turns to show Karolina: once shortly after arrival, then on hover or tap.
    // To keep it turning back and forth, set FLIP_REPEAT_MS to e.g. 8000.
    var flip = document.querySelector('.medallion-flip');
    if (flip) {
        var INTRO_DELAY_MS = 2600, INTRO_HOLD_MS = 4000, FLIP_REPEAT_MS = 0;
        var touched = false;
        var setFlipped = function (on) {
            flip.classList.toggle('is-flipped', on);
            flip.setAttribute('aria-pressed', on);
        };
        flip.addEventListener('click', function () {
            touched = true;
            setFlipped(!flip.classList.contains('is-flipped'));
        });
        flip.addEventListener('mouseenter', function () { touched = true; });

        if (!reduceMotion) {
            var showKarolina = function () {
                if (touched) return;
                setFlipped(true);
                setTimeout(function () {
                    if (touched) return;
                    setFlipped(false);
                    if (FLIP_REPEAT_MS) setTimeout(showKarolina, FLIP_REPEAT_MS);
                }, INTRO_HOLD_MS);
            };
            setTimeout(showKarolina, INTRO_DELAY_MS);
        }
    }

    var ticking = false;
    function onScroll() {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(function () { update(); ticking = false; });
    }

    // Mobile menu: close it when a link is tapped or when tapping anywhere else
    var menu = document.querySelector('.nav-mobile');
    if (menu) {
        document.addEventListener('click', function (e) {
            if (menu.open && (!menu.contains(e.target) || e.target.closest('a'))) menu.open = false;
        });
    }

    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    update();
})();
