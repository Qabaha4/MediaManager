<script lang="ts">
	import AddMediaCard from '$lib/components/add-media-card.svelte';
	import { Skeleton } from '$lib/components/ui/skeleton';
	import type { MetaDataProviderSearchResult } from '$lib/api/api';

	let {
		media,
		isShow,
		isLoading
	}: {
		media: MetaDataProviderSearchResult[];
		isShow: boolean;
		isLoading: boolean;
	} = $props();
</script>

<div class="media-rail">
	{#if isLoading}
		{#each [1, 2, 3, 4] as i (i)}
			<div class="flex flex-col gap-3">
				<Skeleton class="aspect-[2/3] w-full rounded-2xl" />
				<Skeleton class="h-4 w-3/4 rounded-md" />
				<Skeleton class="h-3 w-1/2 rounded-md" />
			</div>
		{/each}
	{:else}
		{#each media.slice(0, 8) as mediaItem (mediaItem.external_id)}
			<AddMediaCard {isShow} result={mediaItem} />
		{/each}
	{/if}
</div>
