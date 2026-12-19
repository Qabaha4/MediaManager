<script lang="ts">
	import * as Card from '$lib/components/ui/card/index.js';
	import { t } from '$lib/i18n.svelte';
	import type { Snippet } from 'svelte';

	let {
		directory,
		isTv,
		children
	}: {
		directory: string;
		isTv: boolean;
		children?: Snippet;
	} = $props();
</script>

<Card.Root class="flex h-full flex-col overflow-hidden">
	<Card.Header>
		<Card.Description class="flex items-center gap-2 text-xs font-semibold text-primary">
			{t('importMedia.ready')}
		</Card.Description>
		<Card.Title class="text-lg leading-tight">
			{isTv ? t('importMedia.detectedTv') : t('importMedia.detectedMovie')}
		</Card.Title>
		<Card.Description>
			{t('importMedia.foundIn')}
			<code
				class="telemetry rounded-md bg-muted px-1.5 py-0.5 font-medium break-all text-foreground"
			>
				{directory}
			</code>
		</Card.Description>
	</Card.Header>
	<Card.Content class="flex flex-1 items-center justify-center">
		{@render children?.()}
	</Card.Content>
</Card.Root>
