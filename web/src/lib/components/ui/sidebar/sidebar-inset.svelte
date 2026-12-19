<script lang="ts">
	import { cn } from '$lib/utils.js';
	import type { WithElementRef } from 'bits-ui';
	import type { HTMLAttributes } from 'svelte/elements';

	let {
		ref = $bindable(null),
		class: className,
		children,
		...restProps
	}: WithElementRef<HTMLAttributes<HTMLElement>> = $props();
</script>

<main
	bind:this={ref}
	class={cn(
		'relative flex min-h-svh min-w-0 flex-1 flex-col bg-background',
		'peer-data-[variant=inset]:min-h-[calc(100svh-theme(spacing.4))] md:peer-data-[variant=inset]:m-2 md:peer-data-[variant=inset]:ms-0 md:peer-data-[variant=inset]:rounded-[1.25rem] md:peer-data-[variant=inset]:border md:peer-data-[variant=inset]:border-border/70 md:peer-data-[variant=inset]:shadow-[inset_0_1px_0_oklch(1_0_0/0.04),0_28px_70px_-45px_oklch(0_0_0/0.7)] md:peer-data-[variant=inset]:peer-data-[state=collapsed]:ms-2 md:overflow-clip',
		className
	)}
	{...restProps}
>
	{@render children?.()}
</main>
