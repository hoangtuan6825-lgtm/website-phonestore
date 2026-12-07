(function () {
    function pad(n) {
        return n < 10 ? '0' + n : '' + n;
    }

    function initFlashCountdown() {
        var root = document.getElementById('cpsFlashSaleRoot');
        if (!root) return;
        var endIso = root.getAttribute('data-flash-end');
        if (!endIso) return;
        var end = new Date(endIso).getTime();
        var fh = root.querySelector('.cps-fh');
        var fm = root.querySelector('.cps-fm');
        var fs = root.querySelector('.cps-fs');

        function tick() {
            var now = Date.now();
            var ms = Math.max(0, end - now);
            var s = Math.floor(ms / 1000);
            var h = Math.floor(s / 3600);
            var m = Math.floor((s % 3600) / 60);
            var sec = s % 60;
            if (fh) fh.textContent = pad(h);
            if (fm) fm.textContent = pad(m);
            if (fs) fs.textContent = pad(sec);
        }

        tick();
        setInterval(tick, 1000);
    }

    function initPreferredCity() {
        var label = document.getElementById('cpsLocLabel');
        try {
            var saved = localStorage.getItem('cpsPreferredCity');
            if (saved && label) label.textContent = saved;
        } catch (e) {}

        document.querySelectorAll('[data-cps-city]').forEach(function (btn) {
            btn.addEventListener('click', function () {
                var city = btn.getAttribute('data-cps-city');
                if (!city) return;
                try {
                    localStorage.setItem('cpsPreferredCity', city);
                } catch (e) {}
                if (label) label.textContent = city;
            });
        });
    }

    function initSearchSuggest() {
        var wrap = document.getElementById('cpsSearchWrap');
        if (!wrap) return;
        var input = document.getElementById('cpsGlobalSearchInput');
        var panel = document.getElementById('cpsSearchSuggest');
        var baseUrl = wrap.getAttribute('data-suggest-url');
        if (!input || !panel || !baseUrl) return;

        var timer = null;

        function hide() {
            panel.hidden = true;
            panel.innerHTML = '';
        }

        function esc(s) {
            return String(s || '')
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/"/g, '&quot;');
        }

        function render(items) {
            if (!items.length) {
                hide();
                return;
            }
            panel.innerHTML = items
                .map(function (it) {
                    var img = esc(it.hinhAnh || '/images/products/product-general.png');
                    var title = esc(it.tenSP);
                    var href = esc(it.url || '#');
                    var price = typeof it.gia === 'number' ? it.gia : parseFloat(it.gia);
                    var priceTxt = isNaN(price)
                        ? '—'
                        : new Intl.NumberFormat('vi-VN').format(Math.round(price)) + ' đ';
                    return (
                        '<a class="dropdown-item d-flex gap-2 py-2 align-items-center cps-suggest-row" href="' +
                        href +
                        '">' +
                        '<img src="' +
                        img +
                        '" width="44" height="44" class="rounded border bg-white flex-shrink-0" alt="" loading="lazy"/>' +
                        '<span class="flex-grow-1 min-w-0"><span class="small fw-semibold d-block text-truncate">' +
                        title +
                        '</span>' +
                        '<span class="text-danger fw-bold small">' +
                        priceTxt +
                        '</span></span></a>'
                    );
                })
                .join('');
            panel.hidden = false;
        }

        input.addEventListener('input', function () {
            clearTimeout(timer);
            var q = input.value.trim();
            if (q.length < 2) {
                hide();
                return;
            }
            timer = setTimeout(function () {
                var sep = baseUrl.indexOf('?') >= 0 ? '&' : '?';
                fetch(baseUrl + sep + 'q=' + encodeURIComponent(q), {
                    headers: { Accept: 'application/json' }
                })
                    .then(function (r) {
                        return r.json();
                    })
                    .then(function (data) {
                        var rows = Array.isArray(data) ? data : [];
                        render(
                            rows.map(function (x) {
                                return {
                                    tenSP: x.tenSP || x.TenSP,
                                    gia: x.gia !== undefined ? x.gia : x.Gia,
                                    hinhAnh: x.hinhAnh !== undefined ? x.hinhAnh : x.HinhAnh,
                                    url: x.url || x.Url || '#'
                                };
                            })
                        );
                    })
                    .catch(function () {
                        hide();
                    });
            }, 260);
        });

        document.addEventListener('click', function (ev) {
            if (!wrap.contains(ev.target)) hide();
        });

        input.addEventListener('keydown', function (ev) {
            if (ev.key === 'Escape') hide();
        });
    }

    function initPubBannerScroll() {
        document.querySelectorAll('[data-cps-pub-banner-scroll="true"]').forEach(function (wrap) {
            var track = wrap.querySelector('.cps-pub-banner-scroll');
            var prev = wrap.querySelector('[data-cps-banner-nav="-1"]');
            var next = wrap.querySelector('[data-cps-banner-nav="1"]');
            if (!track) return;

            function syncNav() {
                var max = track.scrollWidth - track.clientWidth;
                if (max <= 4) {
                    if (prev) prev.hidden = true;
                    if (next) next.hidden = true;
                    return;
                }
                if (prev) prev.hidden = track.scrollLeft <= 4;
                if (next) next.hidden = track.scrollLeft >= max - 4;
            }

            function scrollByDir(dir) {
                var card = track.querySelector('.cps-pub-banner-card');
                var step = card ? card.offsetWidth + 14 : track.clientWidth * 0.85;
                track.scrollBy({ left: dir * step, behavior: 'smooth' });
            }

            if (prev) {
                prev.addEventListener('click', function () {
                    scrollByDir(-1);
                });
            }
            if (next) {
                next.addEventListener('click', function () {
                    scrollByDir(1);
                });
            }

            track.addEventListener('scroll', syncNav, { passive: true });
            window.addEventListener('resize', syncNav);
            syncNav();
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        initFlashCountdown();
        initPreferredCity();
        initSearchSuggest();
        initPubBannerScroll();
    });
})();
