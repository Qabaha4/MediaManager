<script lang="ts" generics="T extends string">
	import { ChevronDown } from 'lucide-svelte';
	import { cn } from '$lib/utils';

	type FilterOption<T extends string> = { value: T; label: string };

	let {
		value = $bindable('' as T),
		label,
		options,
		class: className = ''
	}: {
		value?: T;
		label: string;
		options: FilterOption<T>[];
		class?: string;
	} = $props();
</script>

<div class={cn('relative inline-flex min-w-0', className)}>
	<select
		bind:value
		aria-label={label}
		class="h-10 w-full cursor-pointer appearance-none truncate rounded-[0.65rem] border border-input bg-surface-2/60 ps-3.5 pe-11 text-sm font-medium text-foreground shadow-[inset_0_1px_2px_oklch(0_0_0/0.12)] transition-[border-color,background-color,box-shadow] duration-200 hover:border-brand/40 hover:bg-surface-2 focus-visible:border-brand focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-brand/25 focus-visible:outline-none"
	>
		{#each options as option (option.value)}
			<option value={option.value}>{option.label}</option>
		{/each}
	</select>
	<span
		class="pointer-events-none absolute end-1.5 top-1/2 flex size-7 -translate-y-1/2 items-center justify-center rounded-lg bg-card/80 text-muted-foreground shadow-[0_1px_2px_oklch(0_0_0/0.18)] ring-1 ring-border/70"
		aria-hidden="true"
	>
		<ChevronDown class="size-4" strokeWidth={2.25} />
	</span>
</div>
