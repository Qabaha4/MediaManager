<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import { toast } from 'svelte-sonner';
	import { formatSecondsToOptimalUnit } from '$lib/utils.ts';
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
		selectedSeasonNumbers,
		triggerText = 'Download Selected Seasons'
	}: {
		show: Show;
		selectedSeasonNumbers: number[];
		triggerText?: string;
	} = $props();

	let dialogueState = $state(false);
	let torrentsError: string | null = $state(null);
	let filePathSuffix: string = $state('');
	const torrentSearch = new TorrentSearch();
	let isLoading: boolean = $derived(torrentSearch.status === 'searching');

	const tableColumnHeadings = [
		{ name: t('columns.size'), id: 'size' },
		{ name: t('columns.usenet'), id: 'usenet' },
		{ name: t('columns.seeders'), id: 'seeders' },
		{ name: t('columns.age'), id: 'age' },
		{ name: t('columns.score'), id: 'score' },
		{ name: t('columns.indexer'), id: 'indexer' },
		{ name: t('columns.flags'), id: 'flags' },
		{ name: t('columns.seasons'), id: 'season' }
	];

	async function downloadTorrent(result_id: string) {
		torrentsError = null;

		const { response } = await client.POST('/api/v1/tv/torrents', {
			params: {
				query: {
					show_id: show.id!,
					public_indexer_result_id: result_id,
					override_file_path_suffix: filePathSuffix === '' ? undefined : filePathSuffix
				}
			}
		});

		if (response.status === 409) {
			const errorMessage = t('dialogs.suffixConflictShow', { suffix: filePathSuffix });
			torrentsError = errorMessage;
			toast.error(errorMessage);
		} else if (!response.ok) {
			const errorMessage = t('dialogs.failedDownloadShow', {
				id: show.id ?? '',
				status: response.statusText
			});
			torrentsError = errorMessage;
			toast.error(errorMessage);
		} else {
			toast.success(t('dialogs.downloadStarted'));
		}

		await invalidateAll();
	}

	function isEpisodeRelease(title: string) {
		const lower = title.toLowerCase();

		const episodePatterns = [
			/s\d{1,2}e\d{1,2}/i,
			/\d{1,2}x\d{1,2}/i,
			/\be\d{1,2}\b/i,
			/e\d{1,2}-e?\d{1,2}/i,
			/vol\.?\s?\d+/i
		];

		return episodePatterns.some((regex) => regex.test(lower));
	}

	async function search() {
		if (!selectedSeasonNumbers || selectedSeasonNumbers.length === 0) {
			toast.error(t('dialogs.noSeasonsSelected'));
			return;
		}

		torrentsError = null;
		toast.info(t('dialogs.searchingSeasons', { seasons: selectedSeasonNumbers.join(', ') }));

		const completed = await torrentSearch.collect(() =>
			Promise.all(
				selectedSeasonNumbers.map((seasonNumber) =>
					client
						.GET('/api/v1/tv/torrents', {
							params: {
								query: {
									show_id: show.id!,
									season_number: seasonNumber
								}
							}
						})
						.then((data) => data?.data ?? [])
				)
			)
				.then((results) => results.flat())
				.then((allTorrents) => allTorrents.filter((torrent) => !isEpisodeRelease(torrent.title)))
		);

		if (!completed) {
			const message = torrentSearch.error || t('dialogs.searchFailed');
			toast.error(message);
		}
	}
	import { t } from '$lib/i18n.svelte';
</script>

<DownloadDialogWrapper
	bind:open={dialogueState}
	{triggerText}
	title={t('dialogs.downloadSelectedSeasonsTitle')}
	description={t('dialogs.downloadSelectedSeasonsDesc')}
>
	<div class="flex flex-col gap-3">
		<p class="text-sm text-muted-foreground">
			{t('dialogs.selectedSeasons')}
			<strong>
				{selectedSeasonNumbers.length > 0
					? selectedSeasonNumbers
							.slice()
							.sort((a, b) => a - b)
							.map((n) => `S${String(n).padStart(2, '0')}`)
							.join(', ')
					: t('dialogs.none')}
			</strong>
		</p>

		<Button
			class="w-fit"
			disabled={isLoading || selectedSeasonNumbers.length === 0}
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
			<Table.Cell class="font-medium">{torrent.title}</Table.Cell>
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
			<Table.Cell>
				{torrent.season ?? '-'}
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
