<script lang="ts">
	import '../app.css';
	import { ModeWatcher } from 'mode-watcher';
	import { Toaster } from '$lib/components/ui/sonner/index.js';
	import { resolve } from '$app/paths';
	import { onMount } from 'svelte';
	import * as Tooltip from '$lib/components/ui/tooltip/index.js';
	import { getDirection, getLocale } from '$lib/i18n.svelte';
	import { hydrateCachedAppearance, loadAppearanceFromServer } from '$lib/theme';

	let { children } = $props();

	hydrateCachedAppearance();

	$effect(() => {
		const locale = getLocale();
		const direction = getDirection();
		document.documentElement.lang = locale;
		document.documentElement.dir = direction;
	});

	onMount(() => {
		// Load the server-wide theme saved by an admin (also refreshes the cache).
		loadAppearanceFromServer();
		// Register the PWA service worker (production builds only).
		if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return;
		const swUrl = location.pathname.includes('/web/') ? '/web/sw.js' : '/sw.js';
		navigator.serviceWorker.register(swUrl).catch(() => {
			// Registration can fail on plain-HTTP LAN origins — the app still works.
		});
	});
</script>

<svelte:head>
	<title>MediaManager</title>
	<meta content="Smart PVR for movies and TV shows" name="description" />
	<link href={resolve('/logo.svg', {})} rel="icon" type="image/svg" />
</svelte:head>

<ModeWatcher />
<Toaster />
<Tooltip.Provider delayDuration={200}>
	{@render children()}
</Tooltip.Provider>
