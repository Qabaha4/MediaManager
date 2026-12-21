<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import * as Table from '$lib/components/ui/table/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { ImageOff, Languages, LoaderCircle } from 'lucide-svelte';
	import { getContext } from 'svelte';
	import { toast } from 'svelte-sonner';
	import type { PublicMovie, PublicMovieFile, UserRead } from '$lib/api/api';
	import client from '$lib/api';
	import {
		getFullyQualifiedMediaName,
		getLocalizedMediaName,
		getLocalizedMediaOverview,
		getLocalizedMediaYear,
		getTorrentQualityLabel,
		hasLocalizedMedia
	} from '$lib/utils';
	import { invalidateAll } from '$app/navigation';
	import { page } from '$app/state';
	import TorrentTable from '$lib/components/torrents/torrent-table.svelte';
	import MediaPicture from '$lib/components/media-picture.svelte';
	import DownloadMovieDialog from '$lib/components/download-dialogs/download-movie-dialog.svelte';
	import LibraryCombobox from '$lib/components/library-combobox.svelte';
	import { resolve } from '$app/paths';
	import * as Card from '$lib/components/ui/card/index.js';
	import DeleteMediaDialog from '$lib/components/delete-media-dialog.svelte';
	import CheckmarkX from '$lib/components/checkmark-x.svelte';
	import { getLocale, t } from '$lib/i18n.svelte';

	let movie: PublicMovie = $derived(page.data.movie);
	let movieFiles: PublicMovieFile[] = $derived(page.data.movieFiles);
	let user: () => UserRead = getContext('user');

	let loadingMetadata = $state(false);
	let currentLocale = $derived(getLocale());
	let displayName = $derived(getLocalizedMediaName(movie, currentLocale));
	let displayOverview = $derived(getLocalizedMediaOverview(movie, currentLocale));
	let displayYear = $derived(getLocalizedMediaYear(movie, currentLocale));
	let languageName = $derived(
		currentLocale === 'ar' ? t('nav.languageArabic') : t('nav.languageEnglish')
	);
	let canLoadMetadata = $derived(
		movie.metadata_provider === 'tmdb' && !hasLocalizedMedia(movie, currentLocale)
	);

	async function loadMetadataInCurrentLanguage() {
		if (loadingMetadata || !movie.id) return;
		const language = currentLocale;
		const targetLanguageName = languageName;
		loadingMetadata = true;
		try {
			const { data, error } = await client.POST('/api/v1/movies/{movie_id}/metadata', {
				params: {
					path: { movie_id: movie.id },
					query: {
						language,
						metadata_provider: movie.metadata_provider as 'tmdb' | 'tvdb'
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
</script>

<svelte:head>
	<title>{getFullyQualifiedMediaName(movie)} - MediaManager</title>
	<meta
		content="View details and manage downloads for {getFullyQualifiedMediaName(
			movie
		)} in MediaManager"
		name="description"
	/>
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('nav.movies'), href: resolve('/dashboard/movies', {}) },
		{ label: getFullyQualifiedMediaName(movie) }
	]}
/>
<main class="page-shell">
	<div class="detail-hero-wrap">
		<section class="hero-panel detail-hero">
			<div class="detail-hero-poster">
				{#if movie.id}
					<MediaPicture media={movie} />
				{:else}
					<div class="flex aspect-[2/3] w-full items-center justify-center text-muted-foreground">
						<ImageOff size={48} />
					</div>
				{/if}
			</div>

			<div class="detail-hero-content space-y-4">
				<div class="flex flex-wrap items-center gap-2">
					<span
						class="rounded-full border border-brand/30 bg-brand/10 px-2.5 py-0.5 text-xs font-semibold text-primary"
						>{t('details.movieBadge')}</span
					>
					<span class="meta text-sm">
						{#if displayYear}<span>{displayYear}</span>{/if}
						<span
							>{t('details.defaultLibrary', {
								library: movie.library || t('common.default')
							})}</span
						>
						<span class="capitalize">{movie.metadata_provider}</span>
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
					<Card.Description>{t('details.adminMovieDesc')}</Card.Description>
				</Card.Header>
				<Card.Content class="flex flex-wrap items-center gap-3">
					<LibraryCombobox media={movie} mediaType="movie" />
					<DeleteMediaDialog isShow={false} media={movie} />
				</Card.Content>
			</Card.Root>
			<Card.Root class="bg-surface-2/40 shadow-none">
				<Card.Header class="pb-3">
					<Card.Title class="text-base">{t('details.downloadOptions')}</Card.Title>
					<Card.Description>{t('details.downloadMovieDesc')}</Card.Description>
				</Card.Header>
				<Card.Content class="flex flex-wrap items-center gap-3">
					<DownloadMovieDialog {movie} />
				</Card.Content>
			</Card.Root>
		</div>
	{/if}

	<Card.Root>
		<Card.Header>
			<Card.Title>{t('details.movieFiles')}</Card.Title>
			<Card.Description>
				{t('details.movieFilesDesc')}
			</Card.Description>
		</Card.Header>
		<Card.Content class="min-w-0">
			<Table.Root class="min-w-[28rem]">
				<Table.Caption>{t('details.movieFilesCaption')}</Table.Caption>
				<Table.Header>
					<Table.Row>
						<Table.Head>{t('details.quality')}</Table.Head>
						<Table.Head>{t('details.filePathSuffix')}</Table.Head>
						<Table.Head>{t('details.imported')}</Table.Head>
					</Table.Row>
				</Table.Header>
				<Table.Body>
					{#each movieFiles as file (file)}
						<Table.Row>
							<Table.Cell class="w-24 whitespace-nowrap">
								{getTorrentQualityLabel(file.quality)}
							</Table.Cell>
							<Table.Cell class="min-w-[10rem] whitespace-nowrap">
								{file.file_path_suffix}
							</Table.Cell>
							<Table.Cell class="w-16 font-medium whitespace-nowrap">
								<CheckmarkX state={file.imported} />
							</Table.Cell>
						</Table.Row>
					{:else}
						<Table.Row>
							<Table.Cell colspan={3} class="text-muted-foreground py-6 text-center">
								{t('details.noMovieFiles')}
							</Table.Cell>
						</Table.Row>
					{/each}
				</Table.Body>
			</Table.Root>
		</Card.Content>
	</Card.Root>

	<Card.Root>
		<Card.Header>
			<Card.Title>{t('details.torrentInformation')}</Card.Title>
			<Card.Description>{t('details.movieTorrentsDesc')}</Card.Description>
		</Card.Header>
		<Card.Content class="flex flex-col gap-4">
			<TorrentTable isShow={false} torrents={movie.torrents ?? []} movieId={movie.id} />
		</Card.Content>
	</Card.Root>
</main>
