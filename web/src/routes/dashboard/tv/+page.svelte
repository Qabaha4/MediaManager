<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import PageHeading from '$lib/components/page-heading.svelte';
	import MediaCard from '$lib/components/media-card.svelte';
	import { getFullyQualifiedMediaName, getLocalizedMediaOverview } from '$lib/utils';
	import { resolve } from '$app/paths';
	import ImportCandidatesDialog from '$lib/components/import-media/import-candidates-dialog.svelte';
	import DetectedMediaCard from '$lib/components/import-media/detected-media-card.svelte';
	import type { MediaImportSuggestion } from '$lib/api/api';
	import { getContext } from 'svelte';
	import type { PageProps } from './$types';
	import LoadingBar from '$lib/components/loading-bar.svelte';
	import MediaFilterBar from '$lib/components/media-filter-bar.svelte';
	import {
		applyMediaFilter,
		uniqueLibraries,
		type MediaSort,
		type MediaStatus
	} from '$lib/media-filter';
	import { t } from '$lib/i18n.svelte';
	import { flip } from 'svelte/animate';
	import { cubicOut } from 'svelte/easing';

	let { data }: PageProps = $props();
	let importableShows: () => MediaImportSuggestion[] = getContext('importableShows');
	let query = $state('');
	let sort = $state<MediaSort>('title');
	let library = $state('');
	let status = $state<MediaStatus>('all');
</script>

<svelte:head>
	<title>{t('page.tvTitle')} - MediaManager</title>
	<meta content="Browse and manage your TV show collection in MediaManager" name="description" />
</svelte:head>

<PageHeader
	crumbs={[{ label: t('nav.home'), href: resolve('/dashboard', {}) }, { label: t('nav.tvShows') }]}
/>
<main class="page-shell">
	<PageHeading title={t('page.tvTitle')} subtitle={t('page.tvSubtitle')} />
	{#if importableShows().length > 0}
		<section class="space-y-3">
			<h2 class="text-lg font-semibold tracking-tight">{t('page.readyToImport')}</h2>
			<div class="card-grid">
				{#each importableShows() as importable (importable.directory)}
					<DetectedMediaCard isTv={true} directory={importable.directory}>
						<ImportCandidatesDialog
							isTv={true}
							name={importable.directory}
							candidates={importable.candidates}
						>
							{t('page.importTvShow')}
						</ImportCandidatesDialog>
					</DetectedMediaCard>
				{/each}
			</div>
		</section>
	{/if}
	{#await data.tvShows}
		<LoadingBar />
	{:then tvShows}
		{@const showList = tvShows ?? []}
		{@const filtered = applyMediaFilter(showList, { query, sort, library, status })}
		<MediaFilterBar
			bind:query
			bind:sort
			bind:library
			bind:status
			showStatus
			libraries={uniqueLibraries(showList)}
			shown={filtered.length}
			total={showList.length}
		/>
		<div class="poster-grid">
			{#each filtered as show (show.id)}
				<div class="min-w-0" animate:flip={{ duration: 350, easing: cubicOut }}>
					<MediaCard
						href={resolve('/dashboard/tv/[showId]', { showId: show.id! })}
						title={getFullyQualifiedMediaName(show)}
						overview={getLocalizedMediaOverview({ ...show, year: show.year ?? null })}
						media={show}
					/>
				</div>
			{:else}
				<div class="col-span-full space-y-3 py-10 text-center text-muted-foreground">
					<p>
						{showList.length === 0 ? t('page.noShowsAdded') : t('page.noShowsMatch')}
					</p>
					<p class="flex flex-wrap items-center justify-center gap-x-4 gap-y-1 text-sm">
						<a
							class="font-medium text-primary hover:underline"
							href={resolve('/dashboard/tv/add-show', {})}
						>
							{t('page.addATvShow')}
						</a>
						<!-- eslint-disable svelte/no-navigation-without-resolve -->
						<a
							class="font-medium text-primary hover:underline"
							href={`${resolve('/dashboard/movies/add-movie', {})}?q=${encodeURIComponent(query)}`}
						>
							{t('page.searchMoviesInstead')}
						</a>
						<!-- eslint-enable svelte/no-navigation-without-resolve -->
					</p>
				</div>
			{/each}
		</div>
	{/await}
</main>
