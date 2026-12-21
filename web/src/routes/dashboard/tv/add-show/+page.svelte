<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import { Input } from '$lib/components/ui/input';
	import { Label } from '$lib/components/ui/label';
	import { Button } from '$lib/components/ui/button';
	import { ChevronDown, LoaderCircle, Search, SlidersHorizontal } from 'lucide-svelte';
	import * as Collapsible from '$lib/components/ui/collapsible/index.js';
	import * as RadioGroup from '$lib/components/ui/radio-group/index.js';
	import AddMediaCard from '$lib/components/add-media-card.svelte';
	import MediaSearchSuggestions from '$lib/components/media-search-suggestions.svelte';
	import { onMount, untrack } from 'svelte';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import client from '$lib/api';
	import type { MetaDataProviderSearchResult } from '$lib/api/api';
	import { handleQueryNotificationToast } from '$lib/utils.ts';
	import { getMetadataLanguage, t } from '$lib/i18n.svelte';

	const SUGGESTION_DEBOUNCE_MS = 250;
	const SUGGESTION_LIMIT = 5;

	let searchTerm: string = $state(page.url.searchParams.get('q') ?? '');
	let metadataProvider: 'tmdb' | 'tvdb' = $state('tmdb');
	let data: MetaDataProviderSearchResult[] | null = $state(null);
	let isSearching: boolean = $state(false);
	let searched = $state('');

	let suggestions: MetaDataProviderSearchResult[] = $state([]);
	let suggestionsOpen: boolean = $state(false);
	let isSuggesting: boolean = $state(false);

	let debounceTimer: ReturnType<typeof setTimeout> | undefined;
	let activeController: AbortController | null = null;
	let requestId = 0;
	let suggestionController: AbortController | null = null;
	let suggestionRequestId = 0;
	let mounted = false;

	function clearDebounce() {
		if (debounceTimer !== undefined) {
			clearTimeout(debounceTimer);
			debounceTimer = undefined;
		}
	}

	function dismissSuggestions() {
		clearDebounce();
		suggestionController?.abort();
		suggestionController = null;
		suggestionRequestId += 1;
		isSuggesting = false;
		suggestionsOpen = false;
		if (suggestions.length > 0) suggestions = [];
	}

	async function loadSuggestions(term: string, provider: 'tmdb' | 'tvdb') {
		suggestionController?.abort();
		const controller = new AbortController();
		suggestionController = controller;
		const current = ++suggestionRequestId;
		isSuggesting = true;
		suggestionsOpen = true;
		if (suggestions.length > 0) suggestions = [];
		try {
			const language = getMetadataLanguage();
			const { data: suggestionData } = await client.GET('/api/v1/tv/search', {
				params: {
					query: {
						query: term,
						metadata_provider: provider,
						language
					}
				},
				signal: controller.signal
			});
			if (current !== suggestionRequestId || controller.signal.aborted) return;
			suggestions = ((suggestionData ?? []) as MetaDataProviderSearchResult[]).slice(
				0,
				SUGGESTION_LIMIT
			);
			suggestionsOpen = suggestions.length > 0;
		} catch {
			if (controller.signal.aborted || current !== suggestionRequestId) return;
			suggestions = [];
			suggestionsOpen = false;
		} finally {
			if (current === suggestionRequestId) {
				isSuggesting = false;
				if (suggestionController === controller) suggestionController = null;
			}
		}
	}

	// Show a compact preview dropdown while typing; full results only after Search.
	$effect(() => {
		const term = searchTerm.trim();
		const provider = metadataProvider;
		return untrack(() => {
			if (!mounted) return;
			if (!term || term === searched || isSearching) {
				dismissSuggestions();
				return;
			}
			clearDebounce();
			suggestionController?.abort();
			suggestionController = null;
			suggestionRequestId += 1;
			isSuggesting = false;
			suggestionsOpen = false;
			if (suggestions.length > 0) suggestions = [];
			debounceTimer = setTimeout(() => {
				void loadSuggestions(term, provider);
			}, SUGGESTION_DEBOUNCE_MS);
			return clearDebounce;
		});
	});

	onMount(() => {
		mounted = true;
		void search(searchTerm);
		return () => {
			mounted = false;
			clearDebounce();
			activeController?.abort();
			suggestionController?.abort();
		};
	});

	async function search(query: string) {
		dismissSuggestions();
		activeController?.abort();
		const controller = new AbortController();
		activeController = controller;
		const current = ++requestId;
		const term = query.trim();
		isSearching = true;
		searched = term;
		try {
			const language = getMetadataLanguage();
			const results =
				term.length > 0
					? await client.GET('/api/v1/tv/search', {
							params: {
								query: {
									query: term,
									metadata_provider: metadataProvider,
									language
								}
							},
							signal: controller.signal
						})
					: await client.GET('/api/v1/tv/recommended', {
							params: {
								query: {
									metadata_provider: metadataProvider,
									language
								}
							},
							signal: controller.signal
						});
			if (current !== requestId || controller.signal.aborted) return;
			if (results.data && results.data.length > 0) {
				data = results.data as MetaDataProviderSearchResult[];
			} else {
				data = null;
			}
			handleQueryNotificationToast(results.data?.length ?? 0, term);
		} catch {
			if (controller.signal.aborted || current !== requestId) return;
			data = null;
		} finally {
			if (current === requestId) {
				isSearching = false;
				if (activeController === controller) activeController = null;
			}
		}
	}

	function selectSuggestion(result: MetaDataProviderSearchResult) {
		dismissSuggestions();
		searchTerm = result.name;
		void search(result.name);
	}

	function handleFocusOut(event: FocusEvent) {
		const currentTarget = event.currentTarget as HTMLDivElement | null;
		const next = event.relatedTarget as Node | null;
		if (!currentTarget || !next || !currentTarget.contains(next)) {
			dismissSuggestions();
		}
	}
</script>

<svelte:head>
	<title>{t('addShow.pageTitle')}</title>
	<meta content="Add a new TV show to your MediaManager collection" name="description" />
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('nav.tvShows'), href: resolve('/dashboard/tv', {}) },
		{ label: t('nav.addShowCrumb') }
	]}
/>

<main class="page-shell">
	<section
		class="hero-panel relative z-30 mx-auto w-full max-w-3xl rounded-[1.5rem] border border-border/70 p-4 sm:p-8"
	>
		<div class="mx-auto max-w-xl space-y-2 text-center">
			<h1 class="page-title">{t('addShow.title')}</h1>
			<p class="page-subtitle mx-auto">
				{t('addShow.subtitle')}
			</p>
		</div>

		<form
			class="mx-auto mt-5 flex max-w-xl flex-col gap-3 sm:mt-6"
			onsubmit={(e) => {
				e.preventDefault();
				if (!isSearching) void search(searchTerm);
			}}
		>
			<Label class="sr-only" for="search-box">{t('addShow.nameLabel')}</Label>
			<div class="flex flex-col gap-2 sm:flex-row">
				<div class="relative flex-1" onfocusout={handleFocusOut}>
					<Search
						class="pointer-events-none absolute start-4 top-1/2 z-10 size-4 -translate-y-1/2 text-muted-foreground"
					/>
					<Input
						bind:value={searchTerm}
						id="search-box"
						class="h-11 rounded-full ps-11 text-base sm:h-12"
						placeholder={t('addShow.placeholder')}
						type="search"
						autocomplete="off"
						role="combobox"
						aria-expanded={suggestionsOpen && searchTerm.trim().length > 0}
						aria-controls="show-search-suggestions"
						aria-autocomplete="list"
						onkeydown={(event) => {
							if (event.key === 'Escape') dismissSuggestions();
						}}
					/>
					{#if suggestionsOpen && searchTerm.trim().length > 0}
						<div id="show-search-suggestions">
							<MediaSearchSuggestions
								{suggestions}
								loading={isSuggesting}
								isShow={true}
								listboxLabel={t('addShow.nameLabel')}
								onSelect={selectSuggestion}
							/>
						</div>
					{/if}
				</div>
				<Button
					class="h-11 shrink-0 rounded-full px-5 sm:h-12 sm:px-6"
					size="lg"
					type="submit"
					disabled={isSearching}
				>
					{#if isSearching}
						<LoaderCircle class="animate-spin" />
						{t('add.common.searching')}
					{:else}
						<Search />
						{t('add.common.search')}
					{/if}
				</Button>
			</div>

			<Collapsible.Root class="mt-1">
				<Collapsible.Trigger
					class="group mx-auto inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-xs font-medium text-muted-foreground transition-colors hover:text-foreground"
				>
					<SlidersHorizontal class="size-3.5" />
					{t('add.common.advancedSettings')}
					<ChevronDown
						class="size-3.5 transition-transform duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] group-data-[state=open]:rotate-180"
					/>
				</Collapsible.Trigger>
				<Collapsible.Content>
					<div class="pt-3">
						<div class="rounded-xl border border-border/70 bg-surface-2/50 p-4 text-start">
							<p class="mb-3 text-xs font-medium text-muted-foreground">
								{t('add.common.chooseProvider')}
							</p>
							<RadioGroup.Root class="flex flex-wrap gap-x-6 gap-y-2" bind:value={metadataProvider}>
								<div class="flex items-center gap-2">
									<RadioGroup.Item id="provider-tmdb" value="tmdb" />
									<Label for="provider-tmdb" class="font-normal"
										>{t('add.common.tmdbRecommended')}</Label
									>
								</div>
								<div class="flex items-center gap-2">
									<RadioGroup.Item id="provider-tvdb" value="tvdb" />
									<Label for="provider-tvdb" class="font-normal">{t('add.common.tvdb')}</Label>
								</div>
							</RadioGroup.Root>
						</div>
					</div>
				</Collapsible.Content>
			</Collapsible.Root>
		</form>
	</section>

	{#if data}
		<div class="section-heading">
			<h2>
				{searched ? t('addShow.resultsFor', { query: searched }) : t('addShow.suggested')}
			</h2>
			<span class="telemetry text-muted-foreground"
				>{t('add.common.found', { count: data.length })}</span
			>
		</div>
		<div class="card-grid">
			{#each data as result (result.external_id)}
				<AddMediaCard {result} isShow={true} />
			{/each}
		</div>
	{:else if !isSearching}
		<div
			class="mx-auto max-w-md rounded-2xl border border-dashed border-border px-6 py-10 text-center"
		>
			<p class="font-display text-lg font-semibold tracking-tight">{t('addShow.noResults')}</p>
			<p class="mt-1 text-sm text-muted-foreground">
				{t('addShow.noResultsDesc')}
			</p>
		</div>
	{/if}
</main>
