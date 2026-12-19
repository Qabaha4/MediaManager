<script>
	import { getFullyQualifiedMediaName, getLocalizedPosterStem } from '$lib/utils.js';
	import { getLocale, t } from '$lib/i18n.svelte';
	import { env } from '$env/dynamic/public';

	const apiUrl = env.PUBLIC_API_URL;
	let { media, class: className = undefined } = $props();

	let locale = $derived(getLocale());
	let posterStem = $derived(getLocalizedPosterStem(media, locale));
	let alt = $derived(t('details.posterAlt', { name: getFullyQualifiedMediaName(media) }));
</script>

{#if posterStem}
	<picture>
		<source srcset="{apiUrl}/api/v1/static/image/{posterStem}.avif" type="image/avif" />
		<source srcset="{apiUrl}/api/v1/static/image/{posterStem}.webp" type="image/webp" />
		<img
			{alt}
			class={className ?? 'h-full w-full rounded-lg object-cover'}
			height={600}
			loading="lazy"
			decoding="async"
			src="{apiUrl}/api/v1/static/image/{posterStem}.jpg"
			width={400}
		/>
	</picture>
{/if}
