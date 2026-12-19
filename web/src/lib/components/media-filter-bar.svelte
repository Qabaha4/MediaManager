<script lang="ts">
	import { Input } from '$lib/components/ui/input/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Search, X } from 'lucide-svelte';
	import type { MediaSort, MediaStatus } from '$lib/media-filter';
	import { t } from '$lib/i18n.svelte';

	let {
		query = $bindable(''),
		sort = $bindable<MediaSort>('title'),
		library = $bindable(''),
		status = $bindable<MediaStatus>('all'),
		libraries = [],
		showStatus = false,
		shown = 0,
		total = 0
	}: {
		query?: string;
		sort?: MediaSort;
		library?: string;
		status?: MediaStatus;
		libraries?: string[];
		showStatus?: boolean;
		shown?: number;
		total?: number;
	} = $props();

	const selectClass =
		'h-10 rounded-[0.65rem] border border-input bg-surface-2/60 px-3 text-sm text-foreground shadow-[inset_0_1px_2px_oklch(0_0_0/0.12)] transition-[border-color,background-color] duration-200 hover:border-brand/35 focus-visible:border-brand focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-brand/25 focus-visible:outline-none';

	const hasFilters = $derived(query.trim() !== '' || library !== '' || status !== 'all');

	function reset() {
		query = '';
		library = '';
		status = 'all';
	}
</script>

<div class="flex flex-wrap items-center gap-2">
	<div class="relative min-w-48 flex-1">
		<Search
			class="pointer-events-none absolute start-3.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground"
		/>
		<Input
			bind:value={query}
			type="search"
			placeholder={t('page.searchTitlePlaceholder')}
			aria-label={t('page.searchLibraryAria')}
			class="rounded-full ps-10"
		/>
	</div>
	{#if libraries.length > 1}
		<select bind:value={library} class={selectClass} aria-label={t('page.filterLibraryAria')}>
			<option value="">{t('page.allLibraries')}</option>
			{#each libraries as lib (lib)}
				<option value={lib}>{lib}</option>
			{/each}
		</select>
	{/if}
	{#if showStatus}
		<select bind:value={status} class={selectClass} aria-label={t('page.filterStatusAria')}>
			<option value="all">{t('page.allShows')}</option>
			<option value="ongoing">{t('page.statusOngoing')}</option>
			<option value="ended">{t('page.statusEnded')}</option>
		</select>
	{/if}
	<select bind:value={sort} class={selectClass} aria-label={t('page.sortAria')}>
		<option value="title">{t('page.sortTitle')}</option>
		<option value="year-desc">{t('page.sortNewest')}</option>
		<option value="year-asc">{t('page.sortOldest')}</option>
	</select>
	{#if hasFilters}
		<Button variant="ghost" size="sm" class="rounded-full" onclick={reset}
			><X /> {t('common.clear')}</Button
		>
	{/if}
	<span class="telemetry ms-auto px-1 text-muted-foreground">
		{t('page.shownOf', { shown, total })}
	</span>
</div>
