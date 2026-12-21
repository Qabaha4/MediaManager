<script lang="ts">
	import { ImageOff, LoaderCircle } from 'lucide-svelte';
	import type { MetaDataProviderSearchResult } from '$lib/api/api';
	import { t } from '$lib/i18n.svelte';

	let {
		suggestions,
		loading = false,
		isShow = false,
		listboxLabel = '',
		onSelect
	}: {
		suggestions: MetaDataProviderSearchResult[];
		loading?: boolean;
		isShow?: boolean;
		listboxLabel?: string;
		onSelect: (result: MetaDataProviderSearchResult) => void;
	} = $props();
</script>

<div
	class="absolute inset-x-0 top-full z-50 mt-2 overflow-hidden rounded-2xl border border-border/70 bg-popover text-popover-foreground shadow-[0_24px_50px_-20px_oklch(0_0_0/0.55)]"
	role="listbox"
	aria-label={listboxLabel}
>
	{#if loading && suggestions.length === 0}
		<div class="flex items-center gap-2 px-4 py-3 text-sm text-muted-foreground">
			<LoaderCircle class="size-4 animate-spin" />
			{t('add.common.searching')}
		</div>
	{:else if suggestions.length > 0}
		<ul class="max-h-[22rem] overflow-y-auto p-1.5">
			{#each suggestions as result (result.external_id)}
				<li>
					<button
						type="button"
						role="option"
						aria-selected="false"
						class="flex w-full items-center gap-3 rounded-xl px-2.5 py-2 text-start transition-colors hover:bg-accent focus-visible:bg-accent focus-visible:outline-none"
						onmousedown={(event) => event.preventDefault()}
						onclick={() => onSelect(result)}
					>
						<span class="relative block h-14 w-10 shrink-0 overflow-hidden rounded-lg bg-muted">
							{#if result.poster_path}
								<img
									class="h-full w-full object-cover"
									src={result.poster_path}
									alt=""
									loading="lazy"
									decoding="async"
									width="80"
									height="120"
								/>
							{:else}
								<span class="flex h-full w-full items-center justify-center text-muted-foreground">
									<ImageOff class="size-4" />
								</span>
							{/if}
						</span>
						<span class="flex min-w-0 flex-1 flex-col gap-0.5">
							<span class="flex min-w-0 items-baseline gap-1.5">
								<span class="min-w-0 truncate text-sm font-medium">{result.name}</span>
								{#if result.year != null}
									<span class="shrink-0 text-xs text-muted-foreground">({result.year})</span>
								{/if}
							</span>
							{#if result.overview}
								<span class="block truncate text-xs text-muted-foreground">
									{result.overview}
								</span>
							{/if}
						</span>
						{#if result.added}
							<span
								class="shrink-0 rounded-full border border-border/70 bg-muted/60 px-2 py-0.5 text-[0.65rem] font-medium text-muted-foreground"
							>
								{isShow ? t('addShow.alreadyAdded') : t('addMovie.alreadyAdded')}
							</span>
						{/if}
					</button>
				</li>
			{/each}
		</ul>
	{/if}
</div>
