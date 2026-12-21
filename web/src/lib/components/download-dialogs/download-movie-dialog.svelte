<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import { toast } from 'svelte-sonner';
	import { Badge } from '$lib/components/ui/badge';

	import * as Table from '$lib/components/ui/table';
	import client from '$lib/api';
	import type { Movie } from '$lib/api/api';
	import SelectFilePathSuffixDialog from '$lib/components/download-dialogs/select-file-path-suffix-dialog.svelte';
	import { invalidateAll } from '$app/navigation';
	import TorrentTable from '$lib/components/download-dialogs/torrent-table.svelte';
	import SearchTabs from '$lib/components/download-dialogs/search-tabs.svelte';
	import DownloadDialogWrapper from '$lib/components/download-dialogs/download-dialog-wrapper.svelte';
	import {
		TorrentSearch,
		SEARCH_DEBOUNCE_MS
	} from '$lib/components/download-dialogs/torrent-search.svelte';

	let { movie }: { movie: Movie } = $props();
	let dialogueState = $state(false);
	let torrentsError: string | null = $state(null);
	let queryOverride: string = $state('');
	let filePathSuffix: string = $state('');

	const torrentSearch = new TorrentSearch();
	let tabState: string = $state('basic');
	let isLoading: boolean = $derived(torrentSearch.status === 'searching');
	let debounceTimer: ReturnType<typeof setTimeout> | undefined;

	let advancedMode: boolean = $derived(tabState === 'advanced');

	function clearDebounce() {
		if (debounceTimer !== undefined) {
			clearTimeout(debounceTimer);
			debounceTimer = undefined;
		}
	}

	$effect(() => {
		const advanced = tabState === 'advanced';
		const query = queryOverride.trim();
		if (!dialogueState || !advanced) return;
		clearDebounce();
		if (!query) return;
		torrentSearch.cancel();
		debounceTimer = setTimeout(() => {
			void search({ silent: true });
		}, SEARCH_DEBOUNCE_MS);
		return clearDebounce;
	});

	$effect(() => {
		if (!dialogueState) {
			clearDebounce();
			torrentSearch.cancel();
		}
	});

	const tableColumnHeadings = [
		{ name: t('columns.size'), id: 'size' },
		{ name: t('columns.seeders'), id: 'seeders' },
		{ name: t('columns.score'), id: 'score' },
		{ name: t('columns.indexer'), id: 'indexer' },
		{ name: t('columns.flags'), id: 'flags' }
	];

	async function downloadTorrent(result_id: string) {
		torrentsError = null;
		const { data, response } = await client.POST(`/api/v1/movies/{movie_id}/torrents`, {
			params: {
				path: {
					movie_id: movie.id!
				},
				query: {
					public_indexer_result_id: result_id,
					override_file_path_suffix: filePathSuffix === '' ? undefined : filePathSuffix
				}
			}
		});
		if (response.status === 409) {
			const errorMessage = t('dialogs.suffixConflictMovie', { suffix: filePathSuffix });
			console.warn(errorMessage);
			torrentsError = errorMessage;
			if (dialogueState) toast.info(errorMessage);
		} else if (!response.ok) {
			const errorMessage = t('dialogs.failedDownloadMovie', {
				id: movie.id ?? '',
				status: response.statusText
			});
			console.error(errorMessage);
			torrentsError = errorMessage;
			toast.error(errorMessage);
		} else {
			console.log('Downloading torrent:', data);
			toast.success(t('dialogs.downloadStarted'));
		}
		await invalidateAll();
	}

	async function search(options: { silent?: boolean } = {}) {
		clearDebounce();
		torrentsError = null;
		const completed = await torrentSearch.stream(`/api/v1/movies/${movie.id}/torrents/stream`, {
			search_query_override: advancedMode ? queryOverride.trim() || undefined : undefined
		});
		if (completed && !options.silent) {
			toast.info(t('dialogs.foundTorrents', { count: torrentSearch.results.length }));
		}
	}
	import { t } from '$lib/i18n.svelte';
</script>

<DownloadDialogWrapper
	bind:open={dialogueState}
	triggerText={t('dialogs.downloadMovie')}
	title={t('dialogs.downloadMovieTitle')}
	description={t('dialogs.downloadMovieDesc')}
>
	<SearchTabs
		bind:tabState
		{isLoading}
		bind:queryOverride
		onSearch={() => search()}
		advancedModeHelpText={t('dialogs.advancedQueryMovie')}
	>
		{#snippet basicModeContent()}
			<Button disabled={isLoading} class="w-fit" onclick={() => search()}
				>{t('dialogs.searchTorrents')}</Button
			>
		{/snippet}
	</SearchTabs>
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
			<Table.Cell>{(torrent.size / 1024 / 1024 / 1024).toFixed(2)}GB</Table.Cell>
			<Table.Cell>{torrent.seeders}</Table.Cell>
			<Table.Cell>{torrent.score}</Table.Cell>
			<Table.Cell>{torrent.indexer ?? t('dialogs.unknown')}</Table.Cell>
			<Table.Cell>
				{#each torrent.flags as flag (flag)}
					<Badge variant="outline">{flag}</Badge>
				{/each}
			</Table.Cell>
			<Table.Cell class="text-end">
				<SelectFilePathSuffixDialog
					media={movie}
					bind:filePathSuffix
					callback={() => downloadTorrent(torrent.id ?? '')}
				/>
			</Table.Cell>
		{/snippet}
	</TorrentTable>
</DownloadDialogWrapper>
