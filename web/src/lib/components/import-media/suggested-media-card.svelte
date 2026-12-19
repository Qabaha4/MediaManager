<script lang="ts">
	import { Button } from '$lib/components/ui/button/index.js';
	import MediaDetailsDialog from '$lib/components/media-details-dialog.svelte';
	import * as Card from '$lib/components/ui/card/index.js';
	import { ImageOff, Star } from 'lucide-svelte';
	import type { MetaDataProviderSearchResult } from '$lib/api/api';
	import { t } from '$lib/i18n.svelte';

	let {
		result,
		action,
		isShow = true
	}: {
		result: MetaDataProviderSearchResult;
		action: () => void;
		isShow?: boolean;
	} = $props();
</script>

<div class="media-card group h-full">
	<div class="media-card-surface">
		<div class="relative overflow-hidden bg-muted">
			{#if result.poster_path != null}
				<img
					class="poster aspect-[2/3] w-full transform-gpu object-cover motion-reduce:transform-none"
					src={result.poster_path}
					alt={t('importMedia.posterAlt', { name: result.name })}
					loading="lazy"
					decoding="async"
					width="400"
					height="600"
				/>
			{:else}
				<div class="flex aspect-[2/3] w-full items-center justify-center text-muted-foreground">
					<ImageOff class="h-10 w-10" />
				</div>
			{/if}
			<div
				class="pointer-events-none absolute inset-x-0 bottom-0 h-1/2 bg-gradient-to-t from-black/50 via-black/10 to-transparent opacity-0 transition-opacity duration-500 group-hover:opacity-100"
			></div>
		</div>
		<div class="flex flex-1 flex-col gap-3 p-3.5 sm:p-4">
			<div class="space-y-1">
				<Card.Title class="line-clamp-2 font-display text-sm leading-snug sm:text-base">
					{result.name}
					{#if result.year != null}
						<span class="font-normal text-muted-foreground">({result.year})</span>
					{/if}
				</Card.Title>
				<p
					class="line-clamp-2 text-xs leading-relaxed text-muted-foreground sm:line-clamp-3 sm:text-[0.8rem]"
				>
					{result.overview !== '' ? result.overview : t('common.noOverview')}
				</p>
			</div>
			<div class="mt-auto flex flex-col gap-2.5 pt-1">
				<div class="flex items-center gap-1.5">
					<MediaDetailsDialog
						{result}
						{isShow}
						actionLabel={t('importMedia.importWithMetadata')}
						onAction={() => action()}
						triggerClass="size-8 rounded-lg p-0"
					/>
					<Button class="min-w-0 flex-1" size="sm" onclick={() => action()}>
						<span class="min-[30rem]:hidden">{t('importMedia.import')}</span>
						<span class="hidden min-[30rem]:inline">{t('importMedia.importWithMetadata')}</span>
					</Button>
				</div>
				{#if result.vote_average != null}
					<span class="flex items-center gap-1 text-xs font-medium text-muted-foreground">
						<Star class="size-3.5 fill-warning text-warning" />
						<span class="telemetry text-foreground">{result.vote_average.toFixed(1)}</span>
						<span>/ 10</span>
					</span>
				{/if}
			</div>
		</div>
	</div>
</div>
