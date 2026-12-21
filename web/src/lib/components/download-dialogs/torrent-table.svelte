<script lang="ts">
	import { ArrowDown, ArrowUp, LoaderCircle } from 'lucide-svelte';
	import * as Table from '$lib/components/ui/table';
	import { Button } from '$lib/components/ui/button';
	import { type Snippet } from 'svelte';
	import type { IndexerQueryResult } from '$lib/api/api';
	import type { TorrentSearchStatus } from '$lib/components/download-dialogs/torrent-search.svelte';

	let {
		results = [],
		status = 'idle',
		error = null,
		searchToken = 0,
		columns,
		rowSnippet,
		pageSize = 50
	}: {
		results?: IndexerQueryResult[] | null;
		status?: TorrentSearchStatus;
		error?: string | null;
		searchToken?: number;
		columns: { name: string; id: string }[];
		rowSnippet: Snippet<[IndexerQueryResult]>;
		pageSize?: number;
	} = $props();

	let sortBy = $state({ col: 'score', ascending: false });
	let visibleCount = $state(50);
	let lastSearchToken = $state(-1);

	$effect(() => {
		if (searchToken !== lastSearchToken) {
			lastSearchToken = searchToken;
			visibleCount = pageSize;
		}
	});

	function getSortedColumnState(column: string | undefined): boolean | null {
		if (sortBy.col !== column) return null;
		return sortBy.ascending;
	}

	function toggleSort(column: string) {
		if (column === sortBy.col) {
			sortBy.ascending = !sortBy.ascending;
		} else {
			sortBy = { col: column, ascending: true };
		}
	}
	function sort(
		data: IndexerQueryResult[],
		column: string,
		ascending: boolean
	): IndexerQueryResult[] {
		const modifier = ascending ? 1 : -1;
		return [...data].sort((a, b) => {
			const left = a[column as keyof IndexerQueryResult];
			const right = b[column as keyof IndexerQueryResult];
			let comparison: number;
			if (typeof left === 'number' && typeof right === 'number') {
				comparison = left - right;
			} else {
				comparison = String(left ?? '').localeCompare(String(right ?? ''), undefined, {
					numeric: true
				});
			}
			return comparison * modifier;
		});
	}

	let data = $derived(results ?? []);
	let sortedData = $derived(data.length > 0 ? sort(data, sortBy.col, sortBy.ascending) : []);
	let visibleData = $derived(sortedData.slice(0, visibleCount));
	let remainingCount = $derived(Math.max(0, sortedData.length - visibleCount));
	let hasResults = $derived(data.length > 0);

	import { t } from '$lib/i18n.svelte';
</script>

<div class="mt-4 w-full min-w-0 items-center">
	{#if status === 'searching'}
		<h3 class="mb-2 flex flex-wrap items-center gap-2 text-lg font-semibold">
			<LoaderCircle class="size-4 shrink-0 animate-spin" />
			{t('dialogs.searchingProgress', { count: data.length })}
		</h3>
	{:else if status === 'done'}
		<h3 class="mb-2 text-lg font-semibold">
			{t('dialogs.foundTorrentsTitle')}
			{data.length}
		</h3>
	{/if}
	{#if status === 'error' && error}
		<div class="mb-2 w-full text-sm text-destructive">
			{t('dialogs.errorOccurred', { error })}
		</div>
	{/if}
	<div
		class="max-h-[min(60vh,34rem)] w-full min-w-0 overflow-x-hidden overflow-y-auto overscroll-contain rounded-md border p-2"
	>
		<Table.Root
			class="{columns.length >= 8
				? 'min-w-[64rem]'
				: 'min-w-[52rem]'} [&_td:first-child]:min-w-[14rem] [&_td:first-child]:whitespace-normal [&_td:not(:first-child)]:whitespace-nowrap"
		>
			<Table.Header>
				<Table.Row>
					<Table.Head>{t('columns.title')}</Table.Head>
					{#each columns as column (column.id)}
						<Table.Head onclick={() => toggleSort(column.id)} class="cursor-pointer">
							<div class="inline-flex items-center gap-1">
								{column.name}
								{#if getSortedColumnState(column.id) === true}
									<ArrowUp class="size-3.5 shrink-0" />
								{:else if getSortedColumnState(column.id) === false}
									<ArrowDown class="size-3.5 shrink-0" />
								{:else}
									<!-- Preserve layout (column width) when no sort is applied -->
									<ArrowUp class="invisible size-3.5 shrink-0"></ArrowUp>
								{/if}
							</div>
						</Table.Head>
					{/each}
					<Table.Head class="text-end">{t('common.actions')}</Table.Head>
				</Table.Row>
			</Table.Header>
			<Table.Body>
				{#if hasResults}
					{#each visibleData as torrent (torrent.id)}
						<Table.Row>
							{@render rowSnippet(torrent)}
						</Table.Row>
					{/each}
				{:else if status === 'searching'}
					<Table.Row>
						<Table.Cell colspan={columns.length + 2}>
							<div
								class="flex w-full items-center justify-center gap-2 font-light whitespace-normal"
							>
								<LoaderCircle class="size-4 shrink-0 animate-spin" />
								{t('dialogs.loadingTorrents')}
							</div>
						</Table.Cell>
					</Table.Row>
				{:else if status === 'error'}
					<Table.Row>
						<Table.Cell colspan={columns.length + 2}>
							<div class="w-full text-center whitespace-normal text-destructive">
								{t('dialogs.failedLoadTorrents')}
							</div>
						</Table.Cell>
					</Table.Row>
				{:else if status === 'done'}
					<Table.Row>
						<Table.Cell colspan={columns.length + 2}>
							<div class="w-full text-center font-light whitespace-normal">
								{t('dialogs.noTorrents')}
							</div>
						</Table.Cell>
					</Table.Row>
				{:else}
					<Table.Row>
						<Table.Cell colspan={columns.length + 2}>
							<div class="w-full text-center font-light whitespace-normal">
								{t('dialogs.startSearchHint')}
							</div>
						</Table.Cell>
					</Table.Row>
				{/if}
			</Table.Body>
		</Table.Root>
	</div>
	{#if remainingCount > 0}
		<div class="mt-3 flex justify-center">
			<Button variant="outline" size="sm" onclick={() => (visibleCount += pageSize)}>
				{t('dialogs.loadMore', { count: remainingCount })}
			</Button>
		</div>
	{/if}
</div>
