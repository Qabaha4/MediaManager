<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import PageHeading from '$lib/components/page-heading.svelte';
	import MediaCard from '$lib/components/media-card.svelte';
	import { getFullyQualifiedMediaName, getLocalizedMediaOverview } from '$lib/utils';
	import { resolve } from '$app/paths';
	import type { MediaImportSuggestion } from '$lib/api/api';
	import ImportCandidatesDialog from '$lib/components/import-media/import-candidates-dialog.svelte';
	import DetectedMediaCard from '$lib/components/import-media/detected-media-card.svelte';
	import { getContext } from 'svelte';
	import type { PageProps } from './$types';
	import LoadingBar from '$lib/components/loading-bar.svelte';
	import MediaFilterBar from '$lib/components/media-filter-bar.svelte';
	import { applyMediaFilter, uniqueLibraries, type MediaSort } from '$lib/media-filter';
	import { t } from '$lib/i18n.svelte';
	import { flip } from 'svelte/animate';
	import { cubicOut } from 'svelte/easing';

	let { data }: PageProps = $props();
	let importableMovies: () => MediaImportSuggestion[] = getContext('importableMovies');
	let query = $state('');
	let sort = $state<MediaSort>('title');
	let library = $state('');
</script>

<svelte:head>
	<title>Movies - MediaManager</title>
	<meta content="Browse and manage your movie collection in MediaManager" name="description" />
</svelte:head>

<PageHeader
	crumbs={[{ label: t('nav.home'), href: resolve('/dashboard', {}) }, { label: t('nav.movies') }]}
/>
<main class="page-shell">
	<PageHeading title={t('page.moviesTitle')} subtitle={t('page.moviesSubtitle')} />
	{#if importableMovies().length > 0}
		<section class="space-y-3">
			<h2 class="text-lg font-semibold tracking-tight">{t('page.readyToImport')}</h2>
			<div class="card-grid">
				{#each importableMovies() as importable (importable.directory)}
					<DetectedMediaCard isTv={false} directory={importable.directory}>
						<ImportCandidatesDialog
							isTv={false}
							name={importable.directory}
							candidates={importable.candidates}
						>
							{t('page.importMovie')}
						</ImportCandidatesDialog>
					</DetectedMediaCard>
				{/each}
			</div>
		</section>
	{/if}
	{#await data.movies}
		<LoadingBar />
	{:then movies}
		{@const movieList = movies ?? []}
		{@const filtered = applyMediaFilter(movieList, { query, sort, library })}
		<MediaFilterBar
			bind:query
			bind:sort
			bind:library
			libraries={uniqueLibraries(movieList)}
			shown={filtered.length}
			total={movieList.length}
		/>
		<div class="poster-grid">
			{#each filtered as movie (movie.id)}
				<div class="min-w-0" animate:flip={{ duration: 350, easing: cubicOut }}>
					<MediaCard
						href={resolve('/dashboard/movies/[movieId]', { movieId: movie.id! })}
						title={getFullyQualifiedMediaName(movie)}
						overview={getLocalizedMediaOverview({ ...movie, year: movie.year ?? null })}
						media={movie}
					/>
				</div>
			{:else}
				<div class="col-span-full space-y-3 py-10 text-center text-muted-foreground">
					<p>{movieList.length === 0 ? t('page.noMoviesAdded') : t('page.noMoviesMatch')}</p>
					<p class="flex flex-wrap items-center justify-center gap-x-4 gap-y-1 text-sm">
						<a
							class="font-medium text-primary hover:underline"
							href={resolve('/dashboard/movies/add-movie', {})}
						>
							{t('page.addAMovie')}
						</a>
						<!-- eslint-disable svelte/no-navigation-without-resolve -->
						<a
							class="font-medium text-primary hover:underline"
							href={`${resolve('/dashboard/tv/add-show', {})}?q=${encodeURIComponent(query)}`}
						>
							{t('page.searchTvInstead')}
						</a>
						<!-- eslint-enable svelte/no-navigation-without-resolve -->
					</p>
				</div>
			{/each}
		</div>
	{/await}
</main>
