<script lang="ts">
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import * as Command from '$lib/components/ui/command/index.js';
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { Clapperboard, Download, Home, Settings, Tv, Bell, Plus } from 'lucide-svelte';
	import { getFullyQualifiedMediaName } from '$lib/utils';
	import { t } from '$lib/i18n.svelte';

	let {
		open = $bindable(false),
		movies = [],
		shows = []
	}: {
		open?: boolean;
		// eslint-disable-next-line @typescript-eslint/no-explicit-any
		movies?: any[];
		// eslint-disable-next-line @typescript-eslint/no-explicit-any
		shows?: any[];
	} = $props();

	let query = $state('');

	function go(path: string) {
		open = false;
		query = '';
		// eslint-disable-next-line svelte/no-navigation-without-resolve -- callers pass resolve() paths
		void goto(path);
	}

	const navItems = $derived([
		{ title: t('commandPalette.goDashboard'), icon: Home, path: resolve('/dashboard', {}) },
		{ title: t('commandPalette.goTv'), icon: Tv, path: resolve('/dashboard/tv', {}) },
		{
			title: t('commandPalette.goMovies'),
			icon: Clapperboard,
			path: resolve('/dashboard/movies', {})
		},
		{
			title: t('commandPalette.goDownloads'),
			icon: Download,
			path: resolve('/dashboard/downloads', {})
		},
		{
			title: t('commandPalette.goNotifications'),
			icon: Bell,
			path: resolve('/dashboard/notifications', {})
		},
		{
			title: t('commandPalette.goSettings'),
			icon: Settings,
			path: resolve('/dashboard/settings', {})
		},
		{
			title: t('commandPalette.addMovie'),
			icon: Plus,
			path: resolve('/dashboard/movies/add-movie', {})
		},
		{ title: t('commandPalette.addShow'), icon: Plus, path: resolve('/dashboard/tv/add-show', {}) }
	]);

	const filteredMovies = $derived(
		movies
			.filter(
				(m) => !query || getFullyQualifiedMediaName(m).toLowerCase().includes(query.toLowerCase())
			)
			.slice(0, 8)
	);
	const filteredShows = $derived(
		shows
			.filter(
				(s) => !query || getFullyQualifiedMediaName(s).toLowerCase().includes(query.toLowerCase())
			)
			.slice(0, 8)
	);
</script>

<Dialog.Root bind:open>
	<Dialog.Content class="overflow-hidden p-0">
		<Command.Root shouldFilter={false}>
			<Command.Input placeholder={t('commandPalette.placeholder')} bind:value={query} />
			<Command.List>
				<Command.Empty
					>{query ? t('commandPalette.empty') : t('commandPalette.startTyping')}</Command.Empty
				>
				<Command.Group heading={t('commandPalette.goTo')}>
					{#each navItems.filter((n) => !query || n.title
								.toLowerCase()
								.includes(query.toLowerCase())) as item (item.title)}
						<Command.Item value={item.title} onSelect={() => go(item.path)}>
							<item.icon />
							<span>{item.title}</span>
						</Command.Item>
					{/each}
				</Command.Group>
				{#if query.trim()}
					<Command.Group heading={t('commandPalette.notInLibrary')}>
						<Command.Item
							value={`search movies ${query}`}
							onSelect={() =>
								go(
									`${resolve('/dashboard/movies/add-movie', {})}?q=${encodeURIComponent(query.trim())}`
								)}
						>
							<Plus />
							<span class="truncate"
								>{t('commandPalette.searchMovies', { query: query.trim() })}</span
							>
						</Command.Item>
						<Command.Item
							value={`search tv shows ${query}`}
							onSelect={() =>
								go(
									`${resolve('/dashboard/tv/add-show', {})}?q=${encodeURIComponent(query.trim())}`
								)}
						>
							<Plus />
							<span class="truncate">{t('commandPalette.searchTv', { query: query.trim() })}</span>
						</Command.Item>
					</Command.Group>
				{/if}
				{#if filteredShows.length > 0}
					<Command.Group heading={t('commandPalette.tvShows')}>
						{#each filteredShows as show (show.id)}
							<Command.Item
								value={`${getFullyQualifiedMediaName(show)} tv`}
								onSelect={() => go(resolve('/dashboard/tv/[showId]', { showId: show.id }))}
							>
								<Tv />
								<span class="truncate">{getFullyQualifiedMediaName(show)}</span>
							</Command.Item>
						{/each}
					</Command.Group>
				{/if}
				{#if filteredMovies.length > 0}
					<Command.Group heading={t('commandPalette.movies')}>
						{#each filteredMovies as movie (movie.id)}
							<Command.Item
								value={`${getFullyQualifiedMediaName(movie)} movie`}
								onSelect={() => go(resolve('/dashboard/movies/[movieId]', { movieId: movie.id }))}
							>
								<Clapperboard />
								<span class="truncate">{getFullyQualifiedMediaName(movie)}</span>
							</Command.Item>
						{/each}
					</Command.Group>
				{/if}
			</Command.List>
		</Command.Root>
	</Dialog.Content>
</Dialog.Root>
