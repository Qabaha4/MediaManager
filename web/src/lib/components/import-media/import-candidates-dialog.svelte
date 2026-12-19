<script lang="ts">
	import { Button, buttonVariants } from '$lib/components/ui/button/index.js';
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import { toast } from 'svelte-sonner';
	import client from '$lib/api';
	import type { MetaDataProviderSearchResult } from '$lib/api/api';
	import { Spinner } from '$lib/components/ui/spinner';
	import SuggestedMediaCard from '$lib/components/import-media/suggested-media-card.svelte';
	import { invalidateAll } from '$app/navigation';
	import { getMetadataLanguage, t } from '$lib/i18n.svelte';
	import type { Snippet } from 'svelte';

	let {
		isTv,
		name,
		candidates,
		children
	}: {
		isTv: boolean;
		name: string;
		candidates: MetaDataProviderSearchResult[];
		children?: Snippet;
	} = $props();
	let dialogOpen = $state(false);
	let submitRequestError = $state<string | null>(null);
	let isImporting = $state<boolean>(false);

	async function handleImportMedia(media: MetaDataProviderSearchResult) {
		isImporting = true;
		submitRequestError = null;
		let errored = null;
		const language = getMetadataLanguage();
		if (isTv) {
			let { data } = await client.POST('/api/v1/tv/shows', {
				params: {
					query: {
						metadata_provider: media.metadata_provider as 'tmdb' | 'tvdb',
						show_id: media.external_id,
						language
					}
				}
			});
			let showId = data?.id ?? 'no_id';
			const { error } = await client.POST('/api/v1/tv/importable/{show_id}', {
				params: {
					path: {
						show_id: showId
					},
					query: {
						directory: name
					}
				}
			});
			errored = error;
		} else {
			let { data } = await client.POST('/api/v1/movies', {
				params: {
					query: {
						metadata_provider: media.metadata_provider as 'tmdb' | 'tvdb',
						movie_id: media.external_id,
						language
					}
				}
			});
			let movieId = data?.id ?? 'no_id';
			const { error } = await client.POST('/api/v1/movies/importable/{movie_id}', {
				params: {
					path: {
						movie_id: movieId
					},
					query: {
						directory: name
					}
				}
			});
			errored = error;
		}
		isImporting = false;

		if (errored) {
			toast.error(t('importMedia.importFailed'));
		} else {
			toast.success(t('importMedia.importSuccess'));
		}
		await invalidateAll();
		dialogOpen = false;
	}
</script>

<Dialog.Root bind:open={dialogOpen}>
	<Dialog.Trigger
		class={buttonVariants({ variant: 'default' })}
		onclick={() => {
			dialogOpen = true;
		}}
	>
		{@render children?.()}
	</Dialog.Trigger>
	<Dialog.Content class="max-w-5xl">
		<Dialog.Header>
			<Dialog.Title>
				{isTv
					? t('importMedia.importUnknownTv', { name })
					: t('importMedia.importUnknownMovie', { name })}
			</Dialog.Title>
			<Dialog.Description>
				{isTv ? t('importMedia.selectTv') : t('importMedia.selectMovie')}
			</Dialog.Description>
		</Dialog.Header>
		<div class="grid w-full auto-rows-min grid-cols-2 gap-3 sm:gap-4 lg:grid-cols-3">
			{#if !isImporting}
				{#each candidates as candidate (candidate.external_id)}
					<SuggestedMediaCard
						result={candidate}
						isShow={isTv}
						action={() => handleImportMedia(candidate)}
					></SuggestedMediaCard>
				{:else}
					{isTv ? t('importMedia.noneFoundTv') : t('importMedia.noneFoundMovie')}
				{/each}
			{:else}
				<Spinner class="size-8"></Spinner>
			{/if}
			{#if submitRequestError}
				<p class="col-span-full text-center text-sm text-destructive">{submitRequestError}</p>
			{/if}
		</div>
		<Dialog.Footer>
			<Button disabled={isImporting} onclick={() => (dialogOpen = false)} variant="outline">
				{t('common.cancel')}
			</Button>
		</Dialog.Footer>
	</Dialog.Content>
</Dialog.Root>
