<script lang="ts">
	import { Separator } from '$lib/components/ui/separator/index.js';
	import * as Sidebar from '$lib/components/ui/sidebar/index.js';
	import * as Breadcrumb from '$lib/components/ui/breadcrumb/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Search } from 'lucide-svelte';
	import type { Snippet } from 'svelte';
	import { t } from '$lib/i18n.svelte';

	let {
		crumbs,
		children
	}: {
		/** Breadcrumb trail; the last item is rendered as the current page. */
		crumbs: { label: string; href?: string }[];
		children?: Snippet;
	} = $props();
</script>

<header
	class="sticky top-0 z-30 flex h-14 shrink-0 items-center gap-2 border-b border-border/60 bg-background px-4 sm:h-16 sm:px-6 lg:px-8"
>
	<div class="flex min-w-0 flex-1 items-center gap-2">
		<Sidebar.Trigger class="-ms-1 shrink-0" />
		<Separator class="me-1 h-4 shrink-0" orientation="vertical" />
		<Breadcrumb.Root class="min-w-0">
			<Breadcrumb.List class="flex-nowrap">
				{#each crumbs as crumb, i (crumb.label + i)}
					{#if i > 0}
						<Breadcrumb.Separator class="hidden shrink-0 min-[30rem]:block" />
					{/if}
					<Breadcrumb.Item
						class="min-w-0 {i < crumbs.length - 1 ? 'hidden min-[30rem]:block' : ''}"
					>
						{#if crumb.href && i < crumbs.length - 1}
							<Breadcrumb.Link href={crumb.href} class="truncate">{crumb.label}</Breadcrumb.Link>
						{:else}
							<Breadcrumb.Page class="truncate font-display text-[0.95rem] font-semibold">
								{crumb.label}
							</Breadcrumb.Page>
						{/if}
					</Breadcrumb.Item>
				{/each}
			</Breadcrumb.List>
		</Breadcrumb.Root>
	</div>
	<div class="flex shrink-0 items-center gap-2">
		<Button
			variant="outline"
			size="sm"
			class="gap-2 rounded-full border-border/70 bg-card/50 px-2.5 text-muted-foreground hover:border-brand/50 hover:text-foreground sm:px-3"
			aria-label="{t('nav.search')} (Control K)"
			onclick={() => window.dispatchEvent(new CustomEvent('mm:open-palette'))}
		>
			<Search class="size-3.5" />
			<span class="hidden sm:inline">{t('nav.search')}</span>
			<kbd
				class="telemetry hidden rounded-md border border-border/80 bg-surface-2 px-1.5 py-0.5 md:inline"
				>Ctrl K</kbd
			>
		</Button>
		{#if children}
			{@render children()}
		{/if}
	</div>
</header>
