// Christmas season extras (1 Nov to 26 Dec): a light snowfall over the page,
// and Trixie and Dixie hiding behind a different pair of photos on every visit.
(function () {
    if (!document.documentElement.classList.contains('christmas')) return;
    var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // ---- Snow ----
    var canvas = document.querySelector('.snow-overlay');
    if (canvas && !reduceMotion) {
        var ctx = canvas.getContext('2d');
        var flakes = [];
        var width, height;

        function makeFlake(anywhere) {
            return {
                x: Math.random() * width,
                y: anywhere ? Math.random() * height : -8,
                r: 0.8 + Math.random() * 2.2,
                speed: 0.3 + Math.random() * 0.6,
                drift: Math.random() * Math.PI * 2,
                alpha: 0.5 + Math.random() * 0.4
            };
        }

        function resize() {
            var ratio = window.devicePixelRatio || 1;
            width = window.innerWidth;
            height = window.innerHeight;
            canvas.width = width * ratio;
            canvas.height = height * ratio;
            ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
            var count = Math.round(Math.min(70, width / 18));
            flakes = [];
            for (var i = 0; i < count; i++) flakes.push(makeFlake(true));
        }

        function step() {
            ctx.clearRect(0, 0, width, height);
            // A faint shadow keeps white flakes visible on the light sections
            ctx.shadowColor = 'rgba(59, 21, 32, 0.35)';
            ctx.shadowBlur = 2;
            for (var i = 0; i < flakes.length; i++) {
                var f = flakes[i];
                f.drift += 0.01;
                f.y += f.speed;
                f.x += Math.sin(f.drift) * 0.35;
                if (f.y > height + 8) flakes[i] = makeFlake(false);
                ctx.beginPath();
                ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
                ctx.fillStyle = 'rgba(255, 250, 247,' + f.alpha + ')';
                ctx.fill();
            }
            if (!document.hidden) requestAnimationFrame(step);
        }

        resize();
        window.addEventListener('resize', resize);
        document.addEventListener('visibilitychange', function () { if (!document.hidden) requestAnimationFrame(step); });
        requestAnimationFrame(step);
    }

    // ---- Gift voucher: drops in once per visit, then tucks away as the gift icon ----
    var drop = document.querySelector('.voucher-drop');
    var tab = document.querySelector('.voucher-tab');
    if (tab) {
        var seenDrop = false;
        try { seenDrop = sessionStorage.getItem('voucher-drop') === '1'; } catch (e) {}
        var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        var showTab = function () { tab.classList.add('is-shown'); };
        if (drop && !seenDrop && !still) {
            setTimeout(function () {
                drop.classList.add('is-dropping');
                drop.addEventListener('animationend', function () {
                    drop.remove();
                    showTab();
                }, { once: true });
            }, 900);
            try { sessionStorage.setItem('voucher-drop', '1'); } catch (e) {}
        } else {
            if (drop) drop.remove();
            showTab();
        }
    }

    // ---- Trixie and Dixie ----
    var spots = Array.prototype.slice.call(
        document.querySelectorAll('.speciality-photo, .treatment-photo, .station-video')
    );
    if (spots.length < 2) return;

    // Shuffle so they hide somewhere different each visit
    for (var i = spots.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var tmp = spots[i]; spots[i] = spots[j]; spots[j] = tmp;
    }
    // Peek from "Photo coming soon" tiles first, so they never cover Karolina's work
    spots.sort(function (a, b) {
        return !!b.querySelector('.photo-placeholder') - !!a.querySelector('.photo-placeholder');
    });

    ['trixie', 'dixie'].forEach(function (name, n) {
        var template = document.getElementById('elf-' + name);
        if (!template) return;
        var spot = spots[n];
        var elf = template.content.firstElementChild.cloneNode(true);
        spot.classList.add('elf-spot');
        spot.appendChild(elf);

        var hideTimer;
        elf.addEventListener('click', function () {
            var open = elf.getAttribute('aria-expanded') !== 'true';
            elf.setAttribute('aria-expanded', open);
            clearTimeout(hideTimer);
            if (open) hideTimer = setTimeout(function () { elf.setAttribute('aria-expanded', 'false'); }, 6000);
        });

        if (reduceMotion || !('IntersectionObserver' in window)) {
            elf.classList.add('is-peeking');
            return;
        }
        // Peek up a moment after the photo scrolls into view
        new IntersectionObserver(function (entries, observer) {
            if (entries[0].isIntersecting) {
                setTimeout(function () { elf.classList.add('is-peeking'); }, 900);
                observer.disconnect();
            }
        }, { threshold: 0.6 }).observe(spot);
    });
})();
