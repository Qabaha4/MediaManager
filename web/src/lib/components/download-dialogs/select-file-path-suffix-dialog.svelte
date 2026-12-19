<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import * as Dialog from '$lib/components/ui/dialog';
	import FilePathSuffixSelector from '$lib/components/download-dialogs/file-path-suffix-selector.svelte';
	import type { Movie, Show } from '$lib/api/api';

	let {
		filePathSuffix = $bindable(),
		media,
		callback
	}: {
		filePathSuffix: string;
		media: Movie | Show;
		callback: () => void;
	} = $props();
	let dialogOpen = $state(false);

	function onDownload() {
		callback();
		dialogOpen = false;
	}
	import { t } from '$lib/i18n.svelte';
</script>

<Dialog.Root bind:open={dialogOpen}>
	<Dialog.Trigger>
		<Button class="w-full" onclick={() => (dialogOpen = true)}>{t('dialogs.download')}</Button>
	</Dialog.Trigger>
	<Dialog.Content class="max-w-[600px]">
		<Dialog.Header>
			<Dialog.Title class="mb-1 text-xl font-semibold">{t('dialogs.setSuffixTitle')}</Dialog.Title>
			<Dialog.Description class="mb-4 text-sm">
				{t('dialogs.setSuffixDesc')}
			</Dialog.Description>
		</Dialog.Header>
		<FilePathSuffixSelector bind:filePathSuffix {media} />
		<div class="mt-8 flex justify-between gap-2">
			<Button onclick={() => (dialogOpen = false)} variant="secondary">{t('common.cancel')}</Button>
			<Button onclick={() => onDownload()}>{t('dialogs.downloadTorrent')}</Button>
		</div>
	</Dialog.Content>
</Dialog.Root>
