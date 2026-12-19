<script lang="ts">
	import { Button } from '$lib/components/ui/button/index.js';
	import MediaPicture from '$lib/components/media-picture.svelte';
	import { resolve } from '$app/paths';
	import { Plus, Sparkles } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';
	import {
		getLocalizedMediaName,
		getLocalizedMediaOverview,
		getLocalizedMediaYear
	} from '$lib/utils';
	import type { MediaTranslation } from '$lib/api/api';

	type HeroMedia = {
		id?: string;
		name: string;
		year?: number | null;
		overview?: string | null;
		library?: string | null;
		metadata_language?: string | null;
		metadata_translations?: Record<string, MediaTranslation> | null;
	};

	let { movies = [], shows = [] }: { movies?: HeroMedia[]; shows?: HeroMedia[] } = $props();

	const featuredMovie = $derived(movies.find((m) => m.id));
	const featuredShow = $derived(featuredMovie ? undefined : shows.find((s) => s.id));
	const featured = $derived(featuredMovie ?? featuredShow);
	const featuredName = $derived(
		featured ? getLocalizedMediaName({ ...featured, year: featured.year ?? null }) : ''
	);
	const featuredOverview = $derived(
		featured ? getLocalizedMediaOverview({ ...featured, year: featured.year ?? null }) : ''
	);
	const featuredYear = $derived(
		featured ? getLocalizedMediaYear({ ...featured, year: featured.year ?? null }) : null
	);

	const detailHref = $derived(
		featuredMovie
			? resolve('/dashboard/movies/[movieId]', { movieId: featuredMovie.id ?? '' })
			: featuredShow
				? resolve('/dashboard/tv/[showId]', { showId: featuredShow.id ?? '' })
				: resolve('/dashboard/movies', {})
	);
</script>

<section
	class="hero-panel relative overflow-hidden rounded-[1.75rem] border border-border/70 bg-card"
>
	<div
		class="relative grid items-center gap-8 p-5 sm:grid-cols-[minmax(0,1fr)_auto] sm:gap-8 sm:p-8 lg:gap-14 lg:p-10 lg:ps-14"
	>
		<div class="min-w-0 space-y-5">
			<span
				class="inline-flex items-center gap-1.5 rounded-full border border-brand/30 bg-brand/10 px-3 py-1 text-xs font-semibold text-primary"
			>
				<Sparkles class="size-3.5" />
				{featured ? t('dashboard.inLibrary') : t('dashboard.yourLibrary')}
			</span>

			{#if featured}
				<h1
					class="max-w-[14ch] font-display text-[clamp(2.2rem,6vw,4.5rem)] leading-[1.05] font-bold tracking-[-0.045em] text-balance rtl:leading-[1.2] rtl:tracking-normal"
				>
					{featuredName}
				</h1>
				<div class="meta text-sm">
					<span>{featuredMovie ? t('dashboard.movie') : t('dashboard.tvShow')}</span>
					{#if featuredYear}<span>{featuredYear}</span>{/if}
					<span
						>{t('dashboard.librarySuffix', {
							library: featured.library || t('common.default')
						})}</span
					>
				</div>
				{#if featuredOverview}
					<p
						class="line-clamp-3 max-w-xl text-sm leading-relaxed text-muted-foreground sm:text-base"
					>
						{featuredOverview}
					</p>
				{/if}
				<div class="flex flex-wrap items-center gap-3 pt-1">
					<Button size="lg" href={detailHref}>
						{featuredMovie ? t('dashboard.openMovie') : t('dashboard.openShow')}
					</Button>
					<Button
						size="lg"
						variant="outline"
						href={featuredMovie ? resolve('/dashboard/movies', {}) : resolve('/dashboard/tv', {})}
					>
						{featuredMovie ? t('dashboard.browseMovies') : t('dashboard.browseTv')}
					</Button>
				</div>
				<p class="telemetry text-muted-foreground">
					{t('dashboard.collectionCount', {
						movies: `${movies.length} ${movies.length === 1 ? t('dashboard.movie') : t('nav.movies')}`,
						shows: `${shows.length} ${shows.length === 1 ? t('dashboard.tvShow') : t('nav.tvShows')}`
					})}
				</p>
			{:else}
				<h1
					class="max-w-[14ch] font-display text-[clamp(2.2rem,6vw,4.5rem)] leading-[1.05] font-bold tracking-[-0.045em] text-balance rtl:leading-[1.2] rtl:tracking-normal"
				>
					{t('dashboard.startsHere')}
				</h1>
				<p class="max-w-md text-sm leading-relaxed text-muted-foreground sm:text-base">
					{t('dashboard.startsHereDesc')}
				</p>
				<div class="flex flex-wrap items-center gap-3 pt-1">
					<Button size="lg" href={resolve('/dashboard/movies/add-movie', {})}>
						<Plus />
						{t('dashboard.addMovie')}
					</Button>
					<Button size="lg" variant="outline" href={resolve('/dashboard/tv/add-show', {})}>
						<Plus />
						{t('dashboard.addTvShow')}
					</Button>
				</div>
			{/if}
		</div>

		{#if featured?.id}
			<div class="hero-poster-group mx-auto shrink-0">
				<div class="film-frame w-40 sm:w-40 lg:w-60">
					<div class="overflow-hidden rounded-[0.6rem]">
						<MediaPicture media={featured} class="aspect-[2/3] w-full object-cover" />
					</div>
				</div>
			</div>
		{/if}
	</div>
</section>
