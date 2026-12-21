<script lang="ts">
	import X from '@lucide/svelte/icons/x';
	import Check from '@lucide/svelte/icons/check';
	import { cn } from '$lib/utils.js';

	let { state, class: className }: { state: boolean; class?: string } = $props();
</script>

{#if state}
	<Check class={cn('size-4 shrink-0 stroke-green-500', className)} />
{:else}
	<X class={cn('size-4 shrink-0 stroke-rose-600', className)} />
{/if}
