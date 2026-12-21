<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import { Input } from '$lib/components/ui/input';
	import { Label } from '$lib/components/ui/label';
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
	import { getFullyQualifiedMediaName } from '$lib/utils';
	import {
		TorrentSearch,
		SEARCH_DEBOUNCE_MS
	} from '$lib/components/download-dialogs/torrent-search.svelte';

	let { show }: { show: Show } = $props();

	let dialogueState = $state(false);
	let torrentsError: string | null = $state(null);
	let queryOverride: string = $state('');
	let filePathSuffix: string = $state('');

	const torrentSearch = new TorrentSearch();
	let isLoading: boolean = $derived(torrentSearch.status === 'searching');
	let debounceTimer: ReturnType<typeof setTimeout> | undefined;

	function clearDebounce() {
		if (debounceTimer !== undefined) {
			clearTimeout(debounceTimer);
			debounceTimer = undefined;
		}
	}

	$effect(() => {
		const query = queryOverride;
		if (!dialogueState) return;
		clearDebounce();
		if (!query.trim()) {
			torrentSearch.reset();
			return;
		}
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
			console.warn(errorMessage);
			torrentsError = errorMessage;
			if (dialogueState) toast.info(errorMessage);
		} else if (!response.ok) {
			const errorMessage = t('dialogs.failedDownloadShow', {
				id: show.id ?? '',
				status: response.statusText
			});
			console.error(errorMessage);
			torrentsError = errorMessage;
			toast.error(errorMessage);
		} else {
			toast.success(t('dialogs.downloadStarted'));
		}

		await invalidateAll();
	}

	async function search(options: { silent?: boolean } = {}) {
		clearDebounce();
		const query = queryOverride.trim();
		if (!query) {
			if (!options.silent) toast.error(t('dialogs.enterCustomQuery'));
			return;
		}

		torrentsError = null;
		const completed = await torrentSearch.stream('/api/v1/tv/torrents/stream', {
			show_id: show.id!,
			search_query_override: query
		});

		if (!completed || options.silent) return;
		if (torrentSearch.results.length === 0) {
			toast.info(t('dialogs.noTorrentsFound'));
		} else {
			toast.success(t('dialogs.foundTorrents', { count: torrentSearch.results.length }));
		}
	}
	import { t } from '$lib/i18n.svelte';
</script>

<DownloadDialogWrapper
	bind:open={dialogueState}
	triggerText={t('dialogs.customDownload')}
	title={t('dialogs.customDownloadTitle')}
	description={t('dialogs.customDownloadDesc')}
>
	<div class="grid w-full items-center gap-1.5">
		<Label for="query-override">{t('dialogs.customQueryLabel')}</Label>

		<div class="flex w-full max-w-sm items-center space-x-2">
			<Input
				bind:value={queryOverride}
				id="query-override"
				type="text"
				placeholder={`e.g. ${getFullyQualifiedMediaName(show)} S01 1080p BluRay`}
			/>
			<Button disabled={isLoading} class="w-fit" onclick={() => search()}
				>{t('dialogs.search')}</Button
			>
		</div>

		<p class="text-sm text-muted-foreground">
			{t('dialogs.customQueryHelpShow')}
		</p>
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
			<Table.Cell>{(torrent.size / 1024 / 1024 / 1024).toFixed(2)}GB</Table.Cell>
			<Table.Cell>{torrent.usenet}</Table.Cell>
			<Table.Cell>{torrent.usenet ? 'N/A' : torrent.seeders}</Table.Cell>
			<Table.Cell>
				{torrent.age ? formatSecondsToOptimalUnit(torrent.age) : torrent.usenet ? 'N/A' : ''}
			</Table.Cell>
			<Table.Cell>{torrent.score}</Table.Cell>
			<Table.Cell>{torrent.indexer ?? t('dialogs.unknown')}</Table.Cell>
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
