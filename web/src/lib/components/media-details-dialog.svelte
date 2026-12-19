<script lang="ts">
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Badge } from '$lib/components/ui/badge/index.js';
	import { Check, ImageOff, Info, Languages, LoaderCircle, Plus, Star } from 'lucide-svelte';
	import type { MetaDataProviderSearchResult } from '$lib/api/api';
	import { t } from '$lib/i18n.svelte';

	let {
		result,
		isShow = true,
		actionLabel = '',
		pendingLabel = '',
		onAction,
		pending = false,
		added = false,
		addedHref,
		errorMessage = null,
		triggerClass = '',
		showTriggerLabel = false
	}: {
		result: MetaDataProviderSearchResult;
		isShow?: boolean;
		actionLabel?: string;
		pendingLabel?: string;
		onAction?: () => void;
		pending?: boolean;
		added?: boolean;
		addedHref?: string;
		errorMessage?: string | null;
		triggerClass?: string;
		showTriggerLabel?: boolean;
	} = $props();

	let open = $state(false);
</script>

<Dialog.Root bind:open>
	<Dialog.Trigger
		class="inline-flex shrink-0 items-center justify-center gap-1.5 rounded-xl border border-border bg-card/60 px-2 py-1.5 text-xs font-semibold text-muted-foreground shadow-[inset_0_1px_0_oklch(1_0_0/0.05)] transition-[background-color,border-color,color,transform] duration-300 ease-[cubic-bezier(0.22,1,0.36,1)] hover:border-brand/50 hover:bg-accent hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background focus-visible:outline-none active:scale-[0.97] {triggerClass}"
		aria-label={t('details.viewDetails')}
		title={t('details.viewDetails')}
	>
		<Info class="size-4" />
		{#if showTriggerLabel}
			<span>{t('common.details')}</span>
		{/if}
	</Dialog.Trigger>
	<Dialog.Content class="max-w-2xl overflow-x-hidden overflow-y-auto p-0">
		<div class="grid gap-5 p-5 sm:grid-cols-[10.5rem_1fr] sm:gap-6 sm:p-6">
			<div class="mx-auto w-32 shrink-0 sm:mx-0 sm:w-full">
				<div
					class="aspect-[2/3] overflow-hidden rounded-xl border border-border/70 bg-muted shadow-[0_18px_40px_-24px_oklch(0_0_0/0.6)]"
				>
					{#if result.poster_path != null}
						<img
							class="size-full object-cover"
							src={result.poster_path}
							alt={t('details.posterAlt', { name: result.name })}
							decoding="async"
						/>
					{:else}
						<div class="flex size-full items-center justify-center text-muted-foreground">
							<ImageOff class="size-10" />
						</div>
					{/if}
				</div>
			</div>

			<div class="flex min-w-0 flex-col gap-4">
				<Dialog.Header class="gap-2 pe-8 text-start">
					<Dialog.Title class="font-display text-xl leading-tight font-bold sm:text-2xl">
						{result.name}
						{#if result.year != null}
							<span class="font-medium text-muted-foreground">({result.year})</span>
						{/if}
					</Dialog.Title>
					<Dialog.Description
						class="flex flex-wrap items-center gap-1.5 text-xs text-muted-foreground"
					>
						<Badge variant="secondary">
							{isShow ? t('details.tvShowBadge') : t('details.movieBadge')}
						</Badge>
						<Badge variant="outline" class="telemetry">
							{result.metadata_provider.toUpperCase()}
						</Badge>
					</Dialog.Description>
				</Dialog.Header>

				<div class="flex flex-wrap gap-2 text-xs">
					{#if result.vote_average != null}
						<span
							class="inline-flex items-center gap-1.5 rounded-full border border-warning/25 bg-warning/10 px-2.5 py-1 font-medium text-foreground"
						>
							<Star class="size-3.5 fill-warning text-warning" />
							<span class="telemetry">{result.vote_average.toFixed(1)}</span>
							<span class="text-muted-foreground">/ 10</span>
						</span>
					{/if}
					{#if result.original_language}
						<span
							class="inline-flex items-center gap-1.5 rounded-full border border-border/70 bg-surface-2/70 px-2.5 py-1 font-medium text-muted-foreground"
						>
							<Languages class="size-3.5" />
							<span class="telemetry uppercase">{result.original_language}</span>
						</span>
					{/if}
					<span
						class="telemetry inline-flex items-center gap-1 rounded-full border border-border/70 bg-surface-2/70 px-2.5 py-1 text-muted-foreground"
					>
						{result.metadata_provider.toUpperCase()} · #{result.external_id}
					</span>
				</div>

				<div class="space-y-1.5">
					<h3 class="text-xs font-semibold text-muted-foreground">
						{t('common.overview')}
					</h3>
					<p class="text-sm leading-relaxed text-pretty text-foreground/85">
						{result.overview ? result.overview : t('common.noOverview')}
					</p>
				</div>

				{#if errorMessage}
					<p class="w-full rounded-lg bg-destructive/10 px-3 py-2 text-xs text-destructive">
						{errorMessage}
					</p>
				{/if}

				<div class="mt-auto flex flex-wrap items-center justify-end gap-2 pt-2">
					<Button variant="outline" onclick={() => (open = false)}>
						{t('common.close')}
					</Button>
					{#if added && addedHref}
						<Button href={addedHref} variant="secondary" onclick={() => (open = false)}>
							<Check class="size-4" />
							{t('details.openInLibrary')}
						</Button>
					{:else if onAction}
						<Button onclick={() => onAction()} disabled={pending}>
							{#if pending}
								<LoaderCircle class="animate-spin" />
							{:else}
								<Plus class="size-4" />
							{/if}
							{pending ? pendingLabel : actionLabel}
						</Button>
					{/if}
				</div>
			</div>
		</div>
	</Dialog.Content>
</Dialog.Root>
