<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import DashboardHero from '$lib/components/dashboard-hero.svelte';
	import StatCard from '$lib/components/stats/stat-cards.svelte';
	import IntegrationHealth from '$lib/components/integration-health.svelte';
	import LibraryStats from '$lib/components/library-stats.svelte';
	import RecommendedMediaCarousel from '$lib/components/recommended-media-carousel.svelte';
	import { resolve } from '$app/paths';
	import { onMount } from 'svelte';
	import client from '$lib/api';
	import type { MetaDataProviderSearchResult } from '$lib/api/api.d.ts';
	import type { PageProps } from './$types';
	import { getMetadataLanguage, t } from '$lib/i18n.svelte';
	let { data }: PageProps = $props();
	let recommendedShows: MetaDataProviderSearchResult[] = $state([]);
	let showsLoading = $state(true);

	let recommendedMovies: MetaDataProviderSearchResult[] = $state([]);
	let moviesLoading = $state(true);

	onMount(async () => {
		const language = getMetadataLanguage();
		client.GET('/api/v1/tv/recommended', { params: { query: { language } } }).then((res) => {
			recommendedShows = (res.data ?? []) as MetaDataProviderSearchResult[];
			showsLoading = false;
		});
		client.GET('/api/v1/movies/recommended', { params: { query: { language } } }).then((res) => {
			recommendedMovies = (res.data ?? []) as MetaDataProviderSearchResult[];
			moviesLoading = false;
		});
	});
</script>

<svelte:head>
	<title>Dashboard - MediaManager</title>
	<meta
		content="MediaManager Dashboard - View your recommended movies and TV shows"
		name="description"
	/>
</svelte:head>

<PageHeader crumbs={[{ label: t('nav.home') }]} />
<main class="page-shell">
	<DashboardHero movies={data.movies ?? []} shows={data.tvShows ?? []} />
	<StatCard showCount={data.tvShows?.length ?? 0} moviesCount={data.movies?.length ?? 0}></StatCard>
	<IntegrationHealth />
	<LibraryStats movies={data.movies ?? []} shows={data.tvShows ?? []} />

	<section class="space-y-4">
		<div class="section-heading">
			<h2>{t('dashboard.trendingShows')}</h2>
			<a
				href={resolve('/dashboard/tv/add-show', {})}
				class="text-sm font-semibold text-primary underline-offset-4 hover:underline"
			>
				{t('dashboard.moreRecommendations')}
			</a>
		</div>
		<RecommendedMediaCarousel isLoading={showsLoading} isShow={true} media={recommendedShows} />
	</section>

	<section class="space-y-4">
		<div class="section-heading">
			<h2>{t('dashboard.trendingMovies')}</h2>
			<a
				href={resolve('/dashboard/movies/add-movie', {})}
				class="text-sm font-semibold text-primary underline-offset-4 hover:underline"
			>
				{t('dashboard.moreRecommendations')}
			</a>
		</div>
		<RecommendedMediaCarousel isLoading={moviesLoading} isShow={false} media={recommendedMovies} />
	</section>
</main>
