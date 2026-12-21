<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import { page } from '$app/state';
	import { invalidateAll } from '$app/navigation';
	import * as Table from '$lib/components/ui/table/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import type { PublicEpisodeFile, Season, Show } from '$lib/api/api';
	import CheckmarkX from '$lib/components/checkmark-x.svelte';
	import {
		getFullyQualifiedMediaName,
		getLocalizedEpisodeOverview,
		getLocalizedEpisodeTitle,
		getLocalizedMediaName,
		getLocalizedMediaOverview,
		getLocalizedSeasonName,
		getLocalizedSeasonOverview,
		getTorrentQualityLabel,
		hasLocalizedShowMetadata
	} from '$lib/utils';
	import MediaPicture from '$lib/components/media-picture.svelte';
	import { resolve } from '$app/paths';
	import * as Card from '$lib/components/ui/card/index.js';
	import { ImageOff, Languages, LoaderCircle } from 'lucide-svelte';
	import { toast } from 'svelte-sonner';
	import client from '$lib/api';
	import { getLocale, t } from '$lib/i18n.svelte';

	let episodeFiles: PublicEpisodeFile[] = $derived(page.data.files);
	let season: Season = $derived(page.data.season);
	let show: Show = $derived(page.data.showData);

	let loadingMetadata = $state(false);
	let currentLocale = $derived(getLocale());
	let languageName = $derived(
		currentLocale === 'ar' ? t('nav.languageArabic') : t('nav.languageEnglish')
	);
	let displayName = $derived(getLocalizedSeasonName(season, currentLocale));
	let displayOverview = $derived(getLocalizedSeasonOverview(season, currentLocale));
	let canLoadMetadata = $derived(
		show.metadata_provider === 'tmdb' && !hasLocalizedShowMetadata(show, currentLocale)
	);

	async function loadMetadataInCurrentLanguage() {
		if (loadingMetadata || !show.id) return;
		const language = currentLocale;
		const targetLanguageName = languageName;
		loadingMetadata = true;
		try {
			const { data, error } = await client.POST('/api/v1/tv/shows/{show_id}/metadata', {
				params: {
					path: { show_id: show.id },
					query: {
						language,
						metadata_provider: show.metadata_provider as 'tmdb' | 'tvdb'
					}
				}
			});
			if (error || !data) {
				toast.error(t('details.metadataUpdateFailed', { language: targetLanguageName }));
				return;
			}
			toast.success(t('details.metadataUpdated', { language: targetLanguageName }));
			await invalidateAll();
		} catch {
			toast.error(t('details.metadataUpdateFailed', { language: targetLanguageName }));
		} finally {
			loadingMetadata = false;
		}
	}

	let episodeById = $derived(
		Object.fromEntries(
			season.episodes.map((ep) => [ep.id, `E${String(ep.number).padStart(2, '0')}`])
		)
	);
</script>

<svelte:head>
	<title>{getFullyQualifiedMediaName(show)} - Season {season.number} - MediaManager</title>
	<meta
		content="View episodes and manage downloads for {getFullyQualifiedMediaName(
			show
		)} Season {season.number} in MediaManager"
		name="description"
	/>
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('nav.tvShows'), href: resolve('/dashboard/tv', {}) },
		{
			label: getLocalizedMediaName(show),
			href: resolve('/dashboard/tv/[showId]', { showId: show.id ?? '' })
		},
		{ label: t('details.seasonN', { number: season.number }) }
	]}
/>
<main class="page-shell">
	<div class="detail-hero-wrap">
		<section class="hero-panel detail-hero">
			<div class="detail-hero-poster">
				{#if show.id}
					<MediaPicture media={show} />
				{:else}
					<div
						class="flex aspect-[2/3] w-full items-center justify-center bg-muted text-muted-foreground"
					>
						<ImageOff size={48} />
					</div>
				{/if}
			</div>

			<div class="detail-hero-content space-y-4">
				<a
					href={resolve('/dashboard/tv/[showId]', { showId: show.id ?? '' })}
					class="inline-flex text-sm font-semibold text-primary underline-offset-4 hover:underline"
				>
					← {getFullyQualifiedMediaName(show)}
				</a>
				<div class="flex flex-wrap items-center gap-2">
					<span
						class="rounded-full border border-brand/30 bg-brand/10 px-2.5 py-0.5 text-xs font-semibold text-primary"
						>{t('details.seasonN', { number: season.number })}</span
					>
					<span class="telemetry text-muted-foreground">
						{season.episodes.length}
						{season.episodes.length === 1 ? t('details.episodeOne') : t('details.episodeMany')}
					</span>
				</div>
				<h1 class="page-title">
					{displayName || t('details.seasonN', { number: season.number })}
				</h1>

				{#if displayOverview}
					<p class="max-w-prose text-sm leading-relaxed text-muted-foreground sm:text-[0.95rem]">
						{displayOverview}
					</p>
				{/if}

				{#if canLoadMetadata}
					<div class="detail-hero-actions">
						<Button
							variant="outline"
							size="sm"
							class="rounded-full"
							onclick={loadMetadataInCurrentLanguage}
							disabled={loadingMetadata}
						>
							{#if loadingMetadata}
								<LoaderCircle class="animate-spin" />
								{t('details.loadingMetadata')}
							{:else}
								<Languages />
								{t('details.loadMetadataIn', { language: languageName })}
							{/if}
						</Button>
					</div>
				{/if}

				{#if getLocalizedMediaOverview(show)}
					<details class="group max-w-prose rounded-xl border border-border/70 bg-surface-2/40 p-4">
						<summary
							class="cursor-pointer text-xs font-semibold tracking-wide text-muted-foreground uppercase select-none hover:text-foreground"
						>
							{t('details.seriesOverview')}
						</summary>
						<p class="mt-3 text-sm leading-relaxed text-muted-foreground">
							{getLocalizedMediaOverview(show)}
						</p>
					</details>
				{/if}
			</div>
		</section>
	</div>

	<Card.Root>
		<Card.Header>
			<Card.Title>{t('details.episodesTitle')}</Card.Title>
			<Card.Description>
				{t('details.episodesDesc', {
					name: getFullyQualifiedMediaName(show),
					number: season.number
				})}
			</Card.Description>
		</Card.Header>
		<Card.Content class="w-full min-w-0">
			<Table.Root class="min-w-[40rem]">
				<Table.Header>
					<Table.Row>
						<Table.Head class="w-20">{t('details.episodeOne')}</Table.Head>
						<Table.Head class="w-52">{t('details.title')}</Table.Head>
						<Table.Head class="min-w-[16rem]">{t('common.overview')}</Table.Head>
					</Table.Row>
				</Table.Header>
				<Table.Body>
					{#each season.episodes as episode (episode.id)}
						<Table.Row>
							<Table.Cell class="telemetry w-20 font-medium whitespace-nowrap text-primary">
								E{String(episode.number).padStart(2, '0')}
							</Table.Cell>
							<Table.Cell class="min-w-[12rem] font-medium whitespace-normal"
								>{getLocalizedEpisodeTitle(episode, currentLocale)}</Table.Cell
							>
							<Table.Cell class="min-w-[16rem] whitespace-normal text-muted-foreground">
								<p class="line-clamp-2 text-sm">
									{getLocalizedEpisodeOverview(episode, currentLocale)}
								</p>
							</Table.Cell>
						</Table.Row>
					{:else}
						<Table.Row>
							<Table.Cell colspan={3} class="text-muted-foreground py-6 text-center">
								{t('details.noEpisodes')}
							</Table.Cell>
						</Table.Row>
					{/each}
				</Table.Body>
			</Table.Root>
		</Card.Content>
	</Card.Root>

	<Card.Root>
		<Card.Header>
			<Card.Title>{t('details.downloadedVersions')}</Card.Title>
			<Card.Description>
				{t('details.downloadedVersionsDesc')}
			</Card.Description>
		</Card.Header>
		<Card.Content class="min-w-0">
			<Table.Root class="min-w-[36rem]">
				<Table.Header>
					<Table.Row>
						<Table.Head>{t('details.episodeOne')}</Table.Head>
						<Table.Head>{t('details.quality')}</Table.Head>
						<Table.Head>{t('details.filePathSuffix')}</Table.Head>
						<Table.Head>{t('details.imported')}</Table.Head>
					</Table.Row>
				</Table.Header>
				<Table.Body>
					{#each episodeFiles as file (file)}
						<Table.Row>
							<Table.Cell class="telemetry w-20 font-medium whitespace-nowrap">
								{episodeById[file.episode_id] ?? 'E??'}
							</Table.Cell>
							<Table.Cell class="w-24 whitespace-nowrap">
								{getTorrentQualityLabel(file.quality)}
							</Table.Cell>
							<Table.Cell class="min-w-[10rem] whitespace-nowrap">
								{file.file_path_suffix}
							</Table.Cell>
							<Table.Cell class="w-16 font-medium whitespace-nowrap">
								<CheckmarkX state={file.downloaded} />
							</Table.Cell>
						</Table.Row>
					{:else}
						<Table.Row>
							<Table.Cell colspan={4} class="text-muted-foreground py-6 text-center">
								{t('details.noDownloadedEpisodes')}
							</Table.Cell>
						</Table.Row>
					{/each}
				</Table.Body>
			</Table.Root>
		</Card.Content>
	</Card.Root>
</main>
