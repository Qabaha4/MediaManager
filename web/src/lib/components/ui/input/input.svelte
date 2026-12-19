<script lang="ts">
	import type { HTMLInputAttributes, HTMLInputTypeAttribute } from 'svelte/elements';
	import type { WithElementRef } from 'bits-ui';
	import { cn } from '$lib/utils.js';

	type InputType = Exclude<HTMLInputTypeAttribute, 'file'>;

	type Props = WithElementRef<
		Omit<HTMLInputAttributes, 'type'> &
			({ type: 'file'; files?: FileList } | { type?: InputType; files?: undefined })
	>;

	let {
		ref = $bindable(null),
		value = $bindable(),
		type,
		files = $bindable(),
		class: className,
		dir,
		...restProps
	}: Props = $props();

	const ltrOnly = $derived(type === 'email' || type === 'password');
	const resolvedDir = $derived(ltrOnly ? 'ltr' : dir);
</script>

{#if type === 'file'}
	<input
		bind:this={ref}
		class={cn(
			'flex h-10 w-full rounded-[0.65rem] border border-input bg-surface-2/60 px-3 py-1 text-base shadow-[inset_0_1px_2px_oklch(0_0_0/0.12)] transition-[border-color,box-shadow,background-color] duration-200 file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground/80 hover:border-brand/35 focus-visible:border-brand focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-brand/25 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50 md:text-sm',
			ltrOnly && 'text-left',
			className
		)}
		dir={resolvedDir}
		type="file"
		bind:files
		bind:value
		{...restProps}
	/>
{:else}
	<input
		bind:this={ref}
		class={cn(
			'flex h-10 w-full rounded-[0.65rem] border border-input bg-surface-2/60 px-3 py-1 text-base shadow-[inset_0_1px_2px_oklch(0_0_0/0.12)] transition-[border-color,box-shadow,background-color] duration-200 file:border-0 file:bg-transparent file:text-sm file:font-medium placeholder:text-muted-foreground/80 hover:border-brand/35 focus-visible:border-brand focus-visible:bg-card focus-visible:ring-2 focus-visible:ring-brand/25 focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-50 md:text-sm',
			ltrOnly && 'text-left',
			className
		)}
		dir={resolvedDir}
		{type}
		bind:value
		{...restProps}
	/>
{/if}
