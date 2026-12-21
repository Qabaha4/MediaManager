<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import { toast } from 'svelte-sonner';
	import { formatSecondsToOptimalUnit } from '$lib/utils';
	import * as Table from '$lib/components/ui/table';
	import { Badge } from '$lib/components/ui/badge';
	import client from '$lib/api';
	import type { Show } from '$lib/api/api';
	import SelectFilePathSuffixDialog from '$lib/components/download-dialogs/select-file-path-suffix-dialog.svelte';
	import { invalidateAll } from '$app/navigation';
	import TorrentTable from '$lib/components/download-dialogs/torrent-table.svelte';
	import DownloadDialogWrapper from '$lib/components/download-dialogs/download-dialog-wrapper.svelte';
	import { TorrentSearch } from '$lib/components/download-dialogs/torrent-search.svelte';

	let {
		show,
		selectedEpisodeNumbers,
		triggerText = 'Download Episodes'
	}: {
		show: Show;
		selectedEpisodeNumbers: { seasonNumber: number; episodeNumber: number }[];
		triggerText?: string;
	} = $props();

	let dialogueState = $state(false);
	const torrentSearch = new TorrentSearch();
	let torrentsError: string | null = $state(null);
	let isLoading: boolean = $derived(torrentSearch.status === 'searching');
	let filePathSuffix: string = $state('');

	const tableColumnHeadings = [
		{ name: t('columns.size'), id: 'size' },
		{ name: t('columns.usenet'), id: 'usenet' },
		{ name: t('columns.seeders'), id: 'seeders' },
		{ name: t('columns.age'), id: 'age' },
		{ name: t('columns.score'), id: 'score' },
		{ name: t('columns.indexer'), id: 'indexer' },
		{ name: t('columns.flags'), id: 'flags' }
	];

	function torrentMatchesSelectedEpisodes(
		torrentTitle: string,
		selectedEpisodes: { seasonNumber: number; episodeNumber: number }[]
	) {
		const normalizedTitle = torrentTitle.toLowerCase();

		return selectedEpisodes.some((ep) => {
			const s = String(ep.seasonNumber).padStart(2, '0');
			const e = String(ep.episodeNumber).padStart(2, '0');

			const patterns = [
				`s${s}e${e}`,
				`${s}x${e}`,
				`season ${ep.seasonNumber} episode ${ep.episodeNumber}`
			];

			return patterns.some((pattern) => normalizedTitle.includes(pattern));
		});
	}

	async function search() {
		if (!selectedEpisodeNumbers || selectedEpisodeNumbers.length === 0) {
			toast.error(t('dialogs.noEpisodesSelected'));
			return;
		}

		torrentsError = null;

		const completed = await torrentSearch.collect(() =>
			Promise.all(
				selectedEpisodeNumbers.map((ep) =>
					client
						.GET('/api/v1/tv/torrents', {
							params: {
								query: {
									show_id: show.id!,
									season_number: ep.seasonNumber,
									episode_number: ep.episodeNumber
								}
							}
						})
						.then((r) => r?.data ?? [])
				)
			)
				.then((results) => results.flat())
				.then((allTorrents) =>
					allTorrents.filter((torrent) =>
						torrentMatchesSelectedEpisodes(torrent.title, selectedEpisodeNumbers)
					)
				)
		);

		if (!completed) {
			const message = torrentSearch.error || t('dialogs.searchFailed');
			toast.error(message);
		}
	}

	async function downloadTorrent(result_id: string) {
		const { response } = await client.POST('/api/v1/tv/torrents', {
			params: {
				query: {
					show_id: show.id!,
					public_indexer_result_id: result_id,
					override_file_path_suffix: filePathSuffix === '' ? undefined : filePathSuffix
				}
			}
		});

		if (!response.ok) {
			toast.error(t('dialogs.failedDownload'));
		} else {
			toast.success(t('dialogs.downloadStarted'));
		}

		await invalidateAll();
	}
	import { t } from '$lib/i18n.svelte';
</script>

<DownloadDialogWrapper
	bind:open={dialogueState}
	{triggerText}
	title={t('dialogs.downloadSelectedEpisodesTitle')}
	description={t('dialogs.downloadSelectedEpisodesDesc')}
>
	<div class="flex flex-col gap-3">
		<p class="text-sm text-muted-foreground">
			{t('dialogs.selectedEpisodes')}
			<strong>
				{selectedEpisodeNumbers.length > 0
					? selectedEpisodeNumbers
							.map(
								(e) =>
									`S${String(e.seasonNumber).padStart(2, '0')}E${String(e.episodeNumber).padStart(2, '0')}`
							)
							.join(', ')
					: t('dialogs.none')}
			</strong>
		</p>

		<Button
			class="w-fit"
			disabled={isLoading || selectedEpisodeNumbers.length === 0}
			onclick={search}
		>
			{t('dialogs.searchTorrents')}
		</Button>
	</div>

	{#if torrentsError}
		<div class="my-2 w-full text-center text-destructive">
			{t('dialogs.errorOccurred', { error: torrentsError })}
		</div>
	{/if}

	<TorrentTable
		results={torrentSearch.results}
		status={torrentSearch.status}
		error={torrentSearch.error}
		searchToken={torrentSearch.searchToken}
		columns={tableColumnHeadings}
	>
		{#snippet rowSnippet(torrent)}
			<Table.Cell>{torrent.title}</Table.Cell>
			<Table.Cell>
				{(torrent.size / 1024 / 1024 / 1024).toFixed(2)}GB
			</Table.Cell>
			<Table.Cell>{torrent.usenet}</Table.Cell>
			<Table.Cell>{torrent.usenet ? 'N/A' : torrent.seeders}</Table.Cell>
			<Table.Cell>
				{torrent.age ? formatSecondsToOptimalUnit(torrent.age) : torrent.usenet ? 'N/A' : ''}
			</Table.Cell>
			<Table.Cell>{torrent.score}</Table.Cell>
			<Table.Cell>{torrent.indexer ?? 'unknown'}</Table.Cell>
			<Table.Cell>
				{#if torrent.flags}
					{#each torrent.flags as flag (flag)}
						<Badge variant="outline">{flag}</Badge>
					{/each}
				{/if}
			</Table.Cell>
			<Table.Cell class="text-end">
				<SelectFilePathSuffixDialog
					bind:filePathSuffix
					media={show}
					callback={() => downloadTorrent(torrent.id ?? '')}
				/>
			</Table.Cell>
		{/snippet}
	</TorrentTable>
</DownloadDialogWrapper>
