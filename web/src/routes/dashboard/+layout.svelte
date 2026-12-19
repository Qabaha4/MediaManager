<script lang="ts">
	import AppSidebar from '$lib/components/nav/app-sidebar.svelte';
	import { t } from '$lib/i18n.svelte';
	import * as Sidebar from '$lib/components/ui/sidebar/index.js';
	import type { LayoutProps } from './$types';
	import { setContext } from 'svelte';
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { toast } from 'svelte-sonner';
	import client from '$lib/api';
	import type { MediaImportSuggestion } from '$lib/api/api';
	import CommandPalette from '$lib/components/command-palette.svelte';
	import BottomNav from '$lib/components/bottom-nav.svelte';

	let { data, children }: LayoutProps = $props();
	let paletteOpen = $state(false);

	function onKeydown(event: KeyboardEvent) {
		if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k') {
			event.preventDefault();
			paletteOpen = !paletteOpen;
		}
	}

	$effect(() => {
		const open = () => (paletteOpen = true);
		window.addEventListener('mm:open-palette', open);
		return () => window.removeEventListener('mm:open-palette', open);
	});
	let importableShows: MediaImportSuggestion[] = $state([]);
	let importableMovies: MediaImportSuggestion[] = $state([]);
	setContext('user', () => data.user);
	setContext('importableMovies', () => importableMovies);
	setContext('importableShows', () => importableShows);

	if (!data.user?.is_verified) {
		toast.info(t('auth.verificationRedirect'));
		goto(resolve('/login/verify', {}));
	}

	if (data.user?.is_superuser) {
		client.GET('/api/v1/movies/importable').then(({ data, error }) => {
			if (!error) {
				importableMovies = data;
			}
		});
		client.GET('/api/v1/tv/importable').then(({ data, error }) => {
			if (!error) {
				importableShows = data;
			}
		});
	}
</script>

<svelte:window onkeydown={onKeydown} />

<Sidebar.Provider>
	<AppSidebar />
	<Sidebar.Inset>
		{@render children()}
	</Sidebar.Inset>
</Sidebar.Provider>
<CommandPalette bind:open={paletteOpen} movies={data.movies ?? []} shows={data.tvShows ?? []} />
<BottomNav />
