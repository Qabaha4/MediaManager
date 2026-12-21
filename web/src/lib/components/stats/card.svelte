<script lang="ts">
	import * as Card from '$lib/components/ui/card/index.js';
	import type { Snippet } from 'svelte';
	import { cn } from '$lib/utils';

	// eslint-disable-next-line @typescript-eslint/no-explicit-any
	type IconComponent = any;

	let {
		title,
		footer,
		icon: Icon,
		children,
		valueClass = '',
		footerClass = ''
	}: {
		title: string;
		footer: string;
		icon?: IconComponent;
		children?: Snippet;
		valueClass?: string;
		footerClass?: string;
	} = $props();
</script>

<Card.Root class="stat-card group h-full overflow-hidden p-4 sm:p-5">
	<div class="flex flex-col gap-3">
		<div class="flex items-start justify-between gap-3">
			<p class="text-sm font-medium text-muted-foreground">{title}</p>
			{#if Icon}
				<span
					class="flex size-8 shrink-0 items-center justify-center rounded-lg border border-border/60 bg-surface-2/70 text-muted-foreground transition-colors duration-300 group-hover:border-brand/30 group-hover:text-brand"
				>
					<Icon class="size-4" />
				</span>
			{/if}
		</div>
		<p
			class={cn(
				'font-display text-4xl leading-none font-bold tracking-[-0.035em] tabular-nums sm:text-[2.6rem]',
				valueClass
			)}
		>
			{@render children?.()}
		</p>
		<p class={cn('text-xs leading-relaxed text-muted-foreground', footerClass)}>{footer}</p>
	</div>
</Card.Root>
