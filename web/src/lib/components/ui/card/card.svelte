<script lang="ts">
	import type { WithElementRef } from 'bits-ui';
	import type { HTMLAttributes } from 'svelte/elements';
	import { cn } from '$lib/utils.js';

	let {
		ref = $bindable(null),
		class: className,
		children,
		...restProps
	}: WithElementRef<HTMLAttributes<HTMLDivElement>> = $props();
</script>

<div
	bind:this={ref}
	class={cn(
		'relative rounded-2xl border border-border/80 bg-card text-card-foreground shadow-[0_1px_0_oklch(1_0_0/0.04)_inset,0_16px_40px_-28px_oklch(0_0_0/0.55)]',
		className
	)}
	{...restProps}
>
	{@render children?.()}
</div>
