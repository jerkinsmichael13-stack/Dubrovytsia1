/* Підказка на 3D-сторінках: якщо модель іде повільно, пояснюємо чому й що зробити.
   Міряємо частоту кадрів, коли 3D-полотно вже видно; показуємо раз за відвідування. */
(function () {
	'use strict';
	var KEY = 'x3d-hint-seen';
	try { if (sessionStorage.getItem(KEY)) return; } catch (e) {}

	function canvas() {
		var list = document.querySelectorAll('canvas');
		for (var i = 0; i < list.length; i++) {
			var c = list[i], r = c.getBoundingClientRect();
			if (r.width > 300 && r.height > 200 && r.bottom > 0 && r.top < innerHeight && getComputedStyle(c).visibility !== 'hidden') return c;
		}
		return null;
	}
	function rendererName(c) {
		try {
			var gl = c.getContext('webgl2') || c.getContext('webgl');
			if (!gl) return '';
			var ext = gl.getExtension('WEBGL_debug_renderer_info');
			return String(ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER) || '');
		} catch (e) { return ''; }
	}
	function esc(s) { return String(s).replace(/[&<>"]/g, function (ch) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]; }); }

	function show(fps, name) {
		try { sessionStorage.setItem(KEY, '1'); } catch (e) {}
		var soft = /swiftshader|llvmpipe|softpipe|basic render|software/i.test(name);
		var box = document.createElement('div');
		box.className = 'x3d-hint';
		box.setAttribute('role', 'status');
		var x = fps % 10, y = fps % 100, w = x === 1 && y !== 11 ? 'кадр' : (x >= 2 && x <= 4 && (y < 12 || y > 14) ? 'кадри' : 'кадрів');
		box.innerHTML = '<p class="x3d-hint-t">Модель іде повільно: близько ' + fps + ' ' + w + ' на секунду.</p>' +
			(soft
				? '<p>Браузер малює 3D без відеокарти. Увімкніть у його налаштуваннях пункт «Використовувати апаратне прискорення» і перезапустіть браузер.</p>'
				: '<p>Браузер малює 3D на відеокарті' + (name ? ' <b>' + esc(name.replace(/^ANGLE \(|\)$/g, '')) + '</b>' : '') + '. Якщо в комп’ютері є потужніша відеокарта, у Windows відкрийте «Параметри → Система → Дисплей → Графіка», виберіть свій браузер і поставте «Висока продуктивність». Потім перезапустіть браузер.</p>') +
			'<button type="button">Зрозуміло</button>';
		var css = document.createElement('style');
		css.textContent = '.x3d-hint{position:fixed;z-index:2000;left:50%;bottom:18px;transform:translateX(-50%);width:min(460px,calc(100% - 24px));padding:14px 16px 12px;border-radius:12px;background:rgba(23,18,11,.94);color:#f4e9c8;font:400 13.5px/1.5 Manrope,system-ui,sans-serif;box-shadow:0 18px 40px rgba(0,0,0,.45)}' +
			'.x3d-hint p{margin:0 0 6px}.x3d-hint .x3d-hint-t{font-weight:700;color:#fff8e8}.x3d-hint b{font-weight:600;color:#fff8e8;word-break:break-word}' +
			'.x3d-hint button{margin-top:4px;min-height:34px;padding:0 14px;border:0;border-radius:100px;background:#d4b25a;color:#17120b;font:600 13px Manrope,system-ui,sans-serif;cursor:pointer}';
		document.head.appendChild(css);
		document.body.appendChild(box);
		box.querySelector('button').addEventListener('click', function () { box.remove(); });
	}

	/* чекаємо, поки з’явиться 3D, тоді 5 секунд рахуємо кадри; повторюємо, якщо вкладка була прихована */
	var tries = 0;
	function measure() {
		var c = canvas();
		if (!c) { if (++tries < 180) setTimeout(measure, 1000); return; }
		var frames = 0, t0 = 0;
		function tick(now) {
			if (document.hidden) { setTimeout(measure, 2000); return; }
			if (!t0) t0 = now;
			frames++;
			if (now - t0 < 5000) { requestAnimationFrame(tick); return; }
			var fps = Math.max(1, Math.round((frames - 1) * 1000 / (now - t0)));
			if (fps < 24) show(fps, rendererName(c));
		}
		setTimeout(function () { requestAnimationFrame(tick); }, 4000);
	}
	if (document.readyState === 'complete') measure(); else addEventListener('load', measure);
})();
