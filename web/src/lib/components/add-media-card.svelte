<script lang="ts">
	import ActionIconButton from '$lib/components/action-icon-button.svelte';
	import MediaDetailsDialog from '$lib/components/media-details-dialog.svelte';
	import * as Card from '$lib/components/ui/card/index.js';
	import { Check, ImageOff, LoaderCircle, Plus, Star } from 'lucide-svelte';
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import type { MetaDataProviderSearchResult } from '$lib/api/api';
	import client from '$lib/api';
	import { getMetadataLanguage, t } from '$lib/i18n.svelte';

	let loading = $state(false);
	let errorMessage = $state<string | null>(null);
	let { result, isShow = true }: { result: MetaDataProviderSearchResult; isShow: boolean } =
		$props();

	let addLabel = $derived(isShow ? t('addShow.addButton') : t('addMovie.addButton'));
	let addingLabel = $derived(isShow ? t('addShow.adding') : t('addMovie.adding'));
	let existsLabel = $derived(isShow ? t('addShow.exists') : t('addMovie.exists'));

	async function addMedia() {
		if (loading) return;
		loading = true;
		errorMessage = null;
		const language = getMetadataLanguage();
		let data;
		if (isShow) {
			const response = await client.POST('/api/v1/tv/shows', {
				params: {
					query: {
						show_id: result.external_id,
						metadata_provider: result.metadata_provider as 'tmdb' | 'tvdb',
						language
					}
				}
			});
			data = response.data;
		} else {
			const response = await client.POST('/api/v1/movies', {
				params: {
					query: {
						movie_id: result.external_id,
						metadata_provider: result.metadata_provider as 'tmdb' | 'tvdb',
						language
					}
				}
			});
			data = response.data;
		}

		if (!data?.id) {
			errorMessage = t('common.errorOccurred');
			loading = false;
			return;
		}

		if (isShow) {
			await goto(resolve('/dashboard/tv/[showId]', { showId: data.id }), {
				invalidateAll: true
			});
		} else {
			await goto(resolve('/dashboard/movies/[movieId]', { movieId: data.id }), {
				invalidateAll: true
			});
		}
		loading = false;
	}

	const addedHref = $derived(
		isShow
			? resolve('/dashboard/tv/[showId]', { showId: result.id ?? '' })
			: resolve('/dashboard/movies/[movieId]', { movieId: result.id ?? '' })
	);
</script>

<div class="media-card group h-full">
	<div class="media-card-surface">
		<div class="relative aspect-[2/3] w-full overflow-hidden bg-muted">
			{#if result.poster_path != null}
				<img
					class="poster absolute inset-0 h-full w-full transform-gpu object-cover motion-reduce:transform-none"
					src={result.poster_path}
					alt="{result.name}'s poster"
					loading="lazy"
					decoding="async"
					width="400"
					height="600"
				/>
			{:else}
				<div class="flex h-full w-full items-center justify-center text-muted-foreground">
					<ImageOff class="h-10 w-10 sm:h-12 sm:w-12" />
				</div>
			{/if}
			<div
				class="pointer-events-none absolute inset-0 bg-gradient-to-t from-black/55 via-black/5 to-transparent opacity-0 transition-opacity duration-500 group-hover:opacity-100"
			></div>
		</div>
		<div class="flex flex-1 flex-col gap-1.5 p-2 sm:gap-3 sm:p-3.5">
			<div class="space-y-0.5 sm:space-y-1">
				<Card.Title
					class="line-clamp-2 font-display text-[0.82rem] leading-snug font-bold tracking-tight sm:text-base"
				>
					{result.name}
					{#if result.year != null}
						<span class="font-medium text-muted-foreground">({result.year})</span>
					{/if}
				</Card.Title>
				<p
					class="line-clamp-2 text-[0.68rem] leading-relaxed text-muted-foreground sm:line-clamp-3 sm:text-[0.8rem]"
				>
					{result.overview ? result.overview : t('common.noOverview')}
				</p>
			</div>
			<div class="mt-auto flex items-center justify-between gap-1.5 pt-0.5 sm:gap-2.5 sm:pt-1">
				{#if result.vote_average != null}
					<span
						class="flex min-w-0 items-center gap-0.5 text-[0.65rem] font-medium text-muted-foreground sm:gap-1 sm:text-xs"
					>
						<Star class="size-3 fill-warning text-warning sm:size-3.5" />
						<span class="telemetry text-foreground">{result.vote_average.toFixed(1)}</span>
						<span>/ 10</span>
					</span>
				{:else}
					<span></span>
				{/if}
				<div class="flex shrink-0 items-center gap-1.5">
					<MediaDetailsDialog
						{result}
						{isShow}
						actionLabel={addLabel}
						pendingLabel={addingLabel}
						onAction={addMedia}
						pending={loading}
						added={result.added}
						{addedHref}
						{errorMessage}
						triggerClass="size-9 sm:size-10"
					/>
					{#if result.added}
						<ActionIconButton
							label={existsLabel}
							href={addedHref}
							variant="secondary"
							size="icon"
							class="size-9 rounded-xl sm:size-10"
						>
							<Check class="size-4" />
						</ActionIconButton>
					{:else}
						<ActionIconButton
							label={loading ? addingLabel : addLabel}
							variant="outline"
							size="icon"
							disabled={loading}
							onclick={addMedia}
							class="size-9 rounded-xl border-brand/35 bg-brand/10 text-primary hover:border-brand/60 hover:bg-brand/20 hover:text-primary sm:size-10"
						>
							{#if loading}
								<LoaderCircle class="size-4 animate-spin" />
							{:else}
								<Plus class="size-4" />
							{/if}
						</ActionIconButton>
					{/if}
				</div>
			</div>
			{#if errorMessage}
				<p class="w-full rounded-lg bg-destructive/10 px-2 py-1 text-[0.68rem] text-destructive">
					{errorMessage}
				</p>
			{/if}
		</div>
	</div>
</div>
