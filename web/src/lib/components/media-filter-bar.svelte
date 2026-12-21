<script lang="ts">
	import { Input } from '$lib/components/ui/input/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import FilterSelect from '$lib/components/filter-select.svelte';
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

	const hasFilters = $derived(query.trim() !== '' || library !== '' || status !== 'all');

	const libraryOptions = $derived([
		{ value: '', label: t('page.allLibraries') },
		...libraries.map((lib) => ({ value: lib, label: lib }))
	]);

	const statusOptions = $derived<{ value: MediaStatus; label: string }[]>([
		{ value: 'all', label: t('page.allShows') },
		{ value: 'ongoing', label: t('page.statusOngoing') },
		{ value: 'ended', label: t('page.statusEnded') }
	]);

	const sortOptions = $derived<{ value: MediaSort; label: string }[]>([
		{ value: 'title', label: t('page.sortTitle') },
		{ value: 'year-desc', label: t('page.sortNewest') },
		{ value: 'year-asc', label: t('page.sortOldest') }
	]);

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
		<FilterSelect
			bind:value={library}
			label={t('page.filterLibraryAria')}
			options={libraryOptions}
			class="min-w-36"
		/>
	{/if}
	{#if showStatus}
		<FilterSelect
			bind:value={status}
			label={t('page.filterStatusAria')}
			options={statusOptions}
			class="min-w-36"
		/>
	{/if}
	<FilterSelect
		bind:value={sort}
		label={t('page.sortAria')}
		options={sortOptions}
		class="min-w-36"
	/>
	{#if hasFilters}
		<Button variant="ghost" size="sm" class="rounded-full" onclick={reset}
			><X /> {t('common.clear')}</Button
		>
	{/if}
	<span class="telemetry ms-auto px-1 text-muted-foreground">
		{t('page.shownOf', { shown, total })}
	</span>
</div>
