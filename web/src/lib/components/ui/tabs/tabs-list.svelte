<script lang="ts">
	import { Tabs as TabsPrimitive } from 'bits-ui';
	import { cn } from '$lib/utils.js';

	let { ref = $bindable(null), class: className, ...restProps }: TabsPrimitive.ListProps = $props();
</script>

<TabsPrimitive.List
	bind:ref
	class={cn(
		'inline-flex h-10 items-center justify-center gap-1 rounded-xl border border-border/60 bg-muted/60 p-1 text-muted-foreground shadow-[inset_0_1px_3px_oklch(0_0_0/0.06)]',
		className
	)}
	{...restProps}
/>
