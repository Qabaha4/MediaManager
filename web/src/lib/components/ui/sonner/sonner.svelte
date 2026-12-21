<script lang="ts">
	import { Toaster as Sonner, type ToasterProps as SonnerProps } from 'svelte-sonner';
	import { mode } from 'mode-watcher';
	import {
		CircleCheck,
		CircleX,
		Info,
		LoaderCircle,
		TriangleAlert,
		X
	} from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';

	let { ...restProps }: SonnerProps = $props();
</script>

{#snippet successIcon()}
	<CircleCheck class="size-4" strokeWidth={2.25} />
{/snippet}

{#snippet errorIcon()}
	<CircleX class="size-4" strokeWidth={2.25} />
{/snippet}

{#snippet warningIcon()}
	<TriangleAlert class="size-4" strokeWidth={2.25} />
{/snippet}

{#snippet infoIcon()}
	<Info class="size-4" strokeWidth={2.25} />
{/snippet}

{#snippet loadingIcon()}
	<LoaderCircle class="size-4 animate-spin" strokeWidth={2.25} />
{/snippet}

{#snippet closeIcon()}
	<X class="size-3" strokeWidth={2.25} />
{/snippet}

<Sonner
	theme={mode.current}
	class="mm-toaster"
	position="bottom-right"
	closeButton
	gap={10}
	offset={{ bottom: 24, right: 24 }}
	mobileOffset={{ bottom: 84 }}
	containerAriaLabel={t('toasts.notifications')}
	closeButtonAriaLabel={t('toasts.close')}
	{successIcon}
	{errorIcon}
	{warningIcon}
	{infoIcon}
	{loadingIcon}
	{closeIcon}
	{...restProps}
/>
