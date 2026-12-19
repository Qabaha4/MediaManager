<script lang="ts">
	import type { LayoutProps } from './$types';
	import { t } from '$lib/i18n.svelte';

	let { data, children }: LayoutProps = $props();

	const showData = $derived(data.showData);
	const fetchError = $derived((data as { error?: string }).error || null);
</script>

{#if fetchError}
	<p>{t('details.errorLoadingShow', { error: fetchError })}</p>
{:else if showData}
	{@render children()}
{:else}
	<p>{t('details.loadingShow')}</p>
{/if}
