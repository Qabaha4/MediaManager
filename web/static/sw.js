/* MediaManager service worker — offline app shell + static caching + Web Push.
   API/auth requests are never cached. Bump CACHE_VERSION to invalidate. */
const CACHE_VERSION = 'mm-v1';
const STATIC_CACHE = `${CACHE_VERSION}-static`;
const RUNTIME_CACHE = `${CACHE_VERSION}-runtime`;

self.addEventListener('install', (event) => {
	event.waitUntil(
		caches
			.open(STATIC_CACHE)
			.then((cache) => cache.addAll(['/web/', '/web/manifest.webmanifest']))
			.catch(() => {})
			.then(() => self.skipWaiting())
	);
});

self.addEventListener('activate', (event) => {
	event.waitUntil(
		caches
			.keys()
			.then((keys) =>
				Promise.all(
					keys
						.filter((key) => !key.startsWith(CACHE_VERSION))
						.map((key) => caches.delete(key))
				)
			)
			.then(() => self.clients.claim())
	);
});

self.addEventListener('fetch', (event) => {
	const { request } = event;
	if (request.method !== 'GET') return;

	const url = new URL(request.url);
	if (url.origin !== self.location.origin) return;
	// Never cache API responses (auth, library data must stay fresh/private).
	if (url.pathname.includes('/api/')) return;

	if (request.mode === 'navigate') {
		// Network-first for page loads, fall back to the cached shell offline.
		event.respondWith(
			fetch(request)
				.then((response) => {
					const copy = response.clone();
					caches.open(STATIC_CACHE).then((cache) => cache.put('/web/', copy));
					return response;
				})
				.catch(async () => {
					const cache = await caches.open(STATIC_CACHE);
					return (
						(await cache.match('/web/')) ||
						(await cache.match(request)) ||
						Response.error()
					);
				})
		);
		return;
	}

	// Static assets & images: cache-first, then network (and store).
	if (
		url.pathname.includes('/_app/') ||
		/\.(?:js|css|png|jpg|jpeg|svg|ico|woff2?|webp|avif)$/.test(url.pathname)
	) {
		event.respondWith(
			caches.match(request).then(
				(cached) =>
					cached ||
					fetch(request).then((response) => {
						if (response.ok) {
							const copy = response.clone();
							caches.open(RUNTIME_CACHE).then((cache) => cache.put(request, copy));
						}
						return response;
					})
			)
		);
	}
});

self.addEventListener('push', (event) => {
	let payload = { title: 'MediaManager', body: '', url: '/web/dashboard/notifications' };
	try {
		if (event.data) payload = { ...payload, ...event.data.json() };
	} catch {
		// Non-JSON push payload — use defaults.
	}
	event.waitUntil(
		self.registration.showNotification(payload.title, {
			body: payload.body,
			icon: '/web/icon-192.png',
			badge: '/web/icon-192.png',
			data: { url: payload.url }
		})
	);
});

self.addEventListener('notificationclick', (event) => {
	event.notification.close();
	const target = event.notification.data?.url || '/web/';
	event.waitUntil(
		self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((clients) => {
			for (const client of clients) {
				if ('focus' in client) {
					client.navigate(target);
					return client.focus();
				}
			}
			return self.clients.openWindow(target);
		})
	);
});
