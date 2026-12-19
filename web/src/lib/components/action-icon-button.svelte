<script lang="ts">
	import { Button, type ButtonSize, type ButtonVariant } from '$lib/components/ui/button';
	import * as Tooltip from '$lib/components/ui/tooltip';
	import type { Snippet } from 'svelte';

	let {
		label,
		children,
		variant = 'outline',
		size = 'icon',
		class: className = '',
		disabled = false,
		onclick,
		href,
		type = 'button'
	}: {
		label: string;
		children: Snippet;
		variant?: ButtonVariant;
		size?: ButtonSize;
		class?: string;
		disabled?: boolean;
		onclick?: (event: MouseEvent) => void;
		href?: string;
		type?: 'button' | 'submit' | 'reset';
	} = $props();
</script>

<Tooltip.Root>
	<Tooltip.Trigger>
		{#snippet child({ props })}
			<Button
				{...props}
				{variant}
				{size}
				{href}
				{disabled}
				{onclick}
				{type}
				aria-label={label}
				class="shrink-0 rounded-xl {className}"
			>
				{@render children()}
			</Button>
		{/snippet}
	</Tooltip.Trigger>
	<Tooltip.Content side="top">{label}</Tooltip.Content>
</Tooltip.Root>
