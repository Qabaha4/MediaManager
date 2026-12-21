<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import { goto, invalidateAll } from '$app/navigation';
	import { ImageOff } from 'lucide-svelte';
	import { Ellipsis, Languages, LoaderCircle } from 'lucide-svelte';
	import { Button } from '$lib/components/ui/button/index.js';
	import * as Table from '$lib/components/ui/table/index.js';
	import { getContext } from 'svelte';
	import type { PublicShow, RichShowTorrent, UserRead } from '$lib/api/api';
	import {
		getFullyQualifiedMediaName,
		getLocalizedEpisodeOverview,
		getLocalizedEpisodeTitle,
		getLocalizedMediaName,
		getLocalizedMediaOverview,
		getLocalizedMediaYear,
		getLocalizedSeasonName,
		getLocalizedSeasonOverview,
		hasLocalizedShowMetadata
	} from '$lib/utils';
	import DownloadSelectedSeasonsDialog from '$lib/components/download-dialogs/download-selected-seasons-dialog.svelte';
	import DownloadSelectedEpisodesDialog from '$lib/components/download-dialogs/download-selected-episodes-dialog.svelte';
	import DownloadCustomDialog from '$lib/components/download-dialogs/download-custom-dialog.svelte';
	import CheckmarkX from '$lib/components/checkmark-x.svelte';
	import { page } from '$app/state';
	import TorrentTable from '$lib/components/torrents/torrent-table.svelte';
	import MediaPicture from '$lib/components/media-picture.svelte';
	import { Switch } from '$lib/components/ui/switch/index.js';
	import { toast } from 'svelte-sonner';
	import { Label } from '$lib/components/ui/label';
	import LibraryCombobox from '$lib/components/library-combobox.svelte';
	import * as Card from '$lib/components/ui/card/index.js';
	import DeleteMediaDialog from '$lib/components/delete-media-dialog.svelte';
	import { resolve } from '$app/paths';
	import client from '$lib/api';
	import { Checkbox } from '$lib/components/ui/checkbox';
	import { SvelteSet } from 'svelte/reactivity';
	import { getLocale, t } from '$lib/i18n.svelte';

	let show: PublicShow = $derived(page.data.showData);
	let torrents: RichShowTorrent = $derived(page.data.torrentsData);
	let user: () => UserRead = getContext('user');

	let loadingMetadata = $state(false);
	let currentLocale = $derived(getLocale());
	let displayName = $derived(getLocalizedMediaName(show, currentLocale));
	let displayOverview = $derived(getLocalizedMediaOverview(show, currentLocale));
	let displayYear = $derived(getLocalizedMediaYear(show, currentLocale));
	let languageName = $derived(
		currentLocale === 'ar' ? t('nav.languageArabic') : t('nav.languageEnglish')
	);
	let canLoadMetadata = $derived(
		show.metadata_provider === 'tmdb' && !hasLocalizedShowMetadata(show, currentLocale)
	);

	async function loadMetadataInCurrentLanguage() {
		if (loadingMetadata) return;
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

	let expandedSeasons = $state<Set<string>>(new Set());

	function toggleSeason(seasonId: string) {
		if (expandedSeasons.has(seasonId)) {
			expandedSeasons.delete(seasonId);
		} else {
			expandedSeasons.add(seasonId);
		}
		expandedSeasons = new SvelteSet(expandedSeasons);
	}

	let selectedSeasons = $state<Set<string>>(new Set());

	function toggleSeasonSelection(seasonId: string) {
		if (selectedSeasons.has(seasonId)) {
			selectedSeasons.delete(seasonId);
		} else {
			selectedSeasons.add(seasonId);
		}
		selectedSeasons = new SvelteSet(selectedSeasons);
	}

	let selectedSeasonNumbers = $derived(
		show.seasons.filter((s) => selectedSeasons.has(s.id)).map((s) => s.number)
	);

	let downloadButtonLabel = $derived(
		selectedSeasonNumbers.length === 0
			? t('details.downloadSeasons')
			: `Download Season(s) ${selectedSeasonNumbers
					.slice()
					.sort((a, b) => a - b)
					.map((n) => `S${String(n).padStart(2, '0')}`)
					.join(', ')}`
	);

	let selectedEpisodes = $state<Set<string>>(new Set());

	function toggleEpisodeSelection(episodeId: string) {
		if (selectedEpisodes.has(episodeId)) {
			selectedEpisodes.delete(episodeId);
		} else {
			selectedEpisodes.add(episodeId);
		}
		selectedEpisodes = new SvelteSet(selectedEpisodes);
	}

	let selectedEpisodeNumbers = $derived(
		show.seasons.flatMap((season) =>
			season.episodes
				.filter((ep) => selectedEpisodes.has(ep.id))
				.map((ep) => ({
					seasonNumber: season.number,
					episodeNumber: ep.number
				}))
		)
	);

	let episodeDownloadLabel = $derived(
		selectedEpisodeNumbers.length === 0
			? t('details.downloadEpisodes')
			: `Download Episode(s) ${selectedEpisodeNumbers
					.map(
						(e) =>
							`S${String(e.seasonNumber).padStart(2, '0')}E${String(e.episodeNumber).padStart(
								2,
								'0'
							)}`
					)
					.join(', ')}`
	);

	let continuousDownloadEnabled = $derived(show.continuous_download);

	async function toggle_continuous_download() {
		const { response } = await client.POST('/api/v1/tv/shows/{show_id}/continuousDownload', {
			params: {
				path: { show_id: show.id },
				query: { continuous_download: !continuousDownloadEnabled }
			}
		});
		console.log(
			'Toggling continuous download for show',
			show.name,
			'to',
			!continuousDownloadEnabled
		);
		if (!response.ok) {
			const errorText = await response.text();
			toast.error(t('details.continuousToggleFailed', { error: errorText }));
		} else {
			continuousDownloadEnabled = !continuousDownloadEnabled;
			toast.success(t('details.continuousToggled'));
		}
	}
</script>

<svelte:head>
	<title>{getFullyQualifiedMediaName(show)} - MediaManager</title>
	<meta
		content="View details and manage downloads for {getFullyQualifiedMediaName(
			show
		)} in MediaManager"
		name="description"
	/>
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('nav.tvShows'), href: resolve('/dashboard/tv', {}) },
		{ label: getFullyQualifiedMediaName(show) }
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
				<div class="flex flex-wrap items-center gap-2">
					<span
						class="rounded-full border border-brand/30 bg-brand/10 px-2.5 py-0.5 text-xs font-semibold text-primary"
						>{t('details.tvShowBadge')}</span
					>
					<span class="meta text-sm">
						{#if displayYear}<span>{displayYear}</span>{/if}
						<span>{show.ended ? t('details.ended') : t('details.ongoing')}</span>
						<span
							>{t('details.defaultLibrary', { library: show.library || t('common.default') })}</span
						>
						<span
							>{show.seasons.length}
							{show.seasons.length === 1 ? t('details.seasonOne') : t('details.seasonMany')}</span
						>
						<span class="capitalize">{show.metadata_provider}</span>
					</span>
				</div>
				<h1 class="page-title">{displayName}</h1>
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
			</div>
		</section>
	</div>

	{#if user().is_superuser}
		<div class="detail-actions">
			<Card.Root class="bg-surface-2/40 shadow-none">
				<Card.Header class="pb-3">
					<Card.Title class="text-base">{t('details.adminControls')}</Card.Title>
					<Card.Description>{t('details.adminShowDesc')}</Card.Description>
				</Card.Header>
				<Card.Content class="flex flex-col items-start gap-4">
					{#if !show.ended}
						<div class="flex items-center gap-3">
							<Switch
								bind:checked={() => continuousDownloadEnabled, toggle_continuous_download}
								id="continuous-download-checkbox"
							/>
							<Label for="continuous-download-checkbox" class="font-normal">
								{t('details.enableAutoDownload')}
							</Label>
						</div>
					{/if}
					<div class="flex flex-wrap items-center gap-3">
						<LibraryCombobox media={show} mediaType="tv" />
						<DeleteMediaDialog isShow={true} media={show} />
					</div>
				</Card.Content>
			</Card.Root>

			<Card.Root class="bg-surface-2/40 shadow-none">
				<Card.Header class="pb-3">
					<Card.Title class="text-base">{t('details.downloadOptions')}</Card.Title>
					<Card.Description>{t('details.downloadShowDesc')}</Card.Description>
				</Card.Header>
				<Card.Content class="flex flex-col items-start gap-4">
					{#if selectedSeasonNumbers.length > 0}
						<DownloadSelectedSeasonsDialog
							{show}
							{selectedSeasonNumbers}
							triggerText={downloadButtonLabel}
						/>
					{/if}
					{#if selectedEpisodeNumbers.length > 0}
						<DownloadSelectedEpisodesDialog
							{show}
							{selectedEpisodeNumbers}
							triggerText={episodeDownloadLabel}
						/>
					{/if}
					{#if selectedSeasonNumbers.length === 0 && selectedEpisodeNumbers.length === 0}
						<DownloadCustomDialog {show} />
					{/if}
				</Card.Content>
			</Card.Root>
		</div>
	{/if}
	<Card.Root>
		<Card.Header>
			<Card.Title>{t('details.seasonDetails')}</Card.Title>
			<Card.Description>
				{t('details.seasonDetailsDesc', { name: getFullyQualifiedMediaName(show) })}
			</Card.Description>
		</Card.Header>
		<Card.Content class="w-full min-w-0">
			<Table.Root class="min-w-[52rem]">
				<Table.Caption>{t('details.seasonDetailsCaption')}</Table.Caption>
				<Table.Header>
					<Table.Row>
						<Table.Head class="w-10"></Table.Head>
						<Table.Head class="w-20">{t('details.number')}</Table.Head>
						<Table.Head class="w-24">{t('details.existsOnFile')}</Table.Head>
						<Table.Head class="w-60">{t('details.title')}</Table.Head>
						<Table.Head class="min-w-[16rem]">{t('common.overview')}</Table.Head>
						<Table.Head class="w-16 text-center">{t('details.details')}</Table.Head>
					</Table.Row>
				</Table.Header>
				<Table.Body>
					{#if show.seasons.length > 0}
						{#each show.seasons as season (season.id)}
							<Table.Row
								class="group cursor-pointer transition-colors hover:bg-muted/60"
								onclick={() => toggleSeason(season.id)}
							>
								<Table.Cell class="w-10">
									<Checkbox
										checked={selectedSeasons.has(season.id)}
										onCheckedChange={() => toggleSeasonSelection(season.id)}
										onclick={(e) => e.stopPropagation()}
									/>
								</Table.Cell>
								<Table.Cell class="font-medium whitespace-nowrap">
									S{String(season.number).padStart(2, '0')}
								</Table.Cell>
								<Table.Cell class="font-medium whitespace-nowrap">
									<CheckmarkX state={season.downloaded} />
								</Table.Cell>
								<Table.Cell class="min-w-[12rem] whitespace-normal">
									{getLocalizedSeasonName(season, currentLocale)}
								</Table.Cell>
								<Table.Cell class="min-w-[16rem] whitespace-normal text-muted-foreground">
									{getLocalizedSeasonOverview(season, currentLocale)}
								</Table.Cell>
								<Table.Cell class="w-16 text-center">
									<Button
										variant="ghost"
										size="sm"
										class="size-8 p-0"
										onclick={(e) => {
											e.stopPropagation();
											goto(
												resolve('/dashboard/tv/[showId]/[seasonId]', {
													showId: show.id,
													seasonId: season.id
												})
											);
										}}
										aria-label={t('details.seasonDetails')}
									>
										<Ellipsis size={16} class="text-muted-foreground" />
									</Button>
								</Table.Cell>
							</Table.Row>
							{#if expandedSeasons.has(season.id)}
								{#each season.episodes as episode (episode.id)}
									<Table.Row class="bg-muted/30 hover:bg-muted/30">
										<Table.Cell class="w-10">
											<Checkbox
												checked={selectedEpisodes.has(episode.id)}
												onCheckedChange={() => toggleEpisodeSelection(episode.id)}
												onclick={(e) => e.stopPropagation()}
											/>
										</Table.Cell>
										<Table.Cell class="font-medium whitespace-nowrap">
											E{String(episode.number).padStart(2, '0')}
										</Table.Cell>
										<Table.Cell class="font-medium whitespace-nowrap">
											<CheckmarkX state={episode.downloaded} />
										</Table.Cell>
										<Table.Cell class="min-w-[12rem] whitespace-normal">
											{getLocalizedEpisodeTitle(episode, currentLocale)}
										</Table.Cell>
										<Table.Cell colspan={2} class="whitespace-normal text-muted-foreground">
											{getLocalizedEpisodeOverview(episode, currentLocale)}
										</Table.Cell>
									</Table.Row>
								{/each}
							{/if}
						{/each}
					{:else}
						<Table.Row>
							<Table.Cell colspan={6} class="text-center">{t('details.noSeasonData')}</Table.Cell>
						</Table.Row>
					{/if}
				</Table.Body>
			</Table.Root>
		</Card.Content>
	</Card.Root>
	<Card.Root>
		<Card.Header>
			<Card.Title>{t('details.torrentInformation')}</Card.Title>
			<Card.Description>{t('details.showTorrentsDesc')}</Card.Description>
		</Card.Header>

		<Card.Content class="w-full min-w-0">
			<TorrentTable isShow={true} torrents={torrents.torrents} showId={show.id} />
		</Card.Content>
	</Card.Root>
</main>
