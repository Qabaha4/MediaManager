<script lang="ts">
	import Card from '$lib/components/stats/card.svelte';
	import { animate } from 'animejs';
	import { onMount } from 'svelte';

	// eslint-disable-next-line @typescript-eslint/no-explicit-any
	type IconComponent = any;

	function animateCounter(el: HTMLElement | undefined, target: number, pad = 3) {
		if (!el) return;

		if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
			el.textContent = Math.floor(target).toString().padStart(pad, '0');
			return;
		}

		const obj = { value: 0 };
		el.textContent = (0).toString().padStart(pad, '0');

		animate(obj, {
			value: target,
			duration: 1400,
			easing: 'easeOutExpo',
			onUpdate: () => {
				el.textContent = Math.floor(obj.value).toString().padStart(pad, '0');
			}
		});
	}

	let {
		title,
		footer,
		number,
		icon
	}: { title: string; footer: string; number: number; icon?: IconComponent } = $props();
	let element: HTMLSpanElement;
	let numberString = $derived(number?.toString().padStart(3, '0'));

	onMount(async () => {
		animateCounter(element, number, 3);
	});
</script>

{#snippet value()}
	<span bind:this={element}>{numberString ?? 'Error'}</span>
{/snippet}

<Card {title} {footer} {icon}>
	{@render value()}
</Card>
