<script lang="ts">
	import { Button, buttonVariants } from '$lib/components/ui/button';
	import * as Dialog from '$lib/components/ui/dialog';
	import type { MovieTorrent, RichSeasonTorrent } from '$lib/api/api';
	import { Switch } from '$lib/components/ui/switch';
	import { Label } from '$lib/components/ui/label';
	import client from '$lib/api';
	import { toast } from 'svelte-sonner';
	import { invalidateAll } from '$app/navigation';
	import ActionIconButton from '$lib/components/action-icon-button.svelte';
	import * as Tooltip from '$lib/components/ui/tooltip';
	import { Pencil } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';

	let {
		torrent,
		iconOnly = false
	}: {
		torrent: MovieTorrent | RichSeasonTorrent;
		iconOnly?: boolean;
	} = $props();
	let dialogOpen = $state(false);
	let importedState = $derived(torrent.imported);

	async function closeDialog() {
		dialogOpen = false;
	}
	async function saveTorrent() {
		const { error } = await client.PATCH('/api/v1/torrent/{torrent_id}/status', {
			params: {
				path: {
					torrent_id: torrent.torrent_id!
				},
				query: {
					imported: importedState
				}
			}
		});
		if (error) {
			toast.error(t('torrents.updateFailed'));
			return;
		}
		await invalidateAll();
		await closeDialog();
	}
</script>

<Dialog.Root bind:open={dialogOpen}>
	{#if iconOnly}
		<Tooltip.Root>
			<Tooltip.Trigger>
				{#snippet child({ props })}
					<Dialog.Trigger
						{...props}
						class={buttonVariants({
							variant: 'outline',
							size: 'icon',
							class: 'shrink-0 rounded-xl'
						})}
						aria-label={t('torrents.editTitle')}
					>
						<Pencil class="size-4" />
					</Dialog.Trigger>
				{/snippet}
			</Tooltip.Trigger>
			<Tooltip.Content side="top">{t('torrents.editTitle')}</Tooltip.Content>
		</Tooltip.Root>
	{:else}
		<Dialog.Trigger>
			<Button class="w-full" onclick={() => (dialogOpen = true)}>{t('torrents.editTitle')}</Button>
		</Dialog.Trigger>
	{/if}
	<Dialog.Content class="max-w-[600px]">
		<Dialog.Header>
			<Dialog.Title class="mb-1 text-xl font-semibold">{t('torrents.editTitle')}</Dialog.Title>
			<Dialog.Description class="mb-4 text-sm">
				{t('torrents.editDescription', { name: torrent.torrent_title })}
			</Dialog.Description>
		</Dialog.Header>
		<div class="flex gap-2">
			<Label for="imported-state">
				{t('torrents.editImported', {
					state: importedState ? t('torrents.isImported') : t('torrents.isNotImported')
				})}
			</Label>
			<Switch bind:checked={importedState} id="imported-state" />
		</div>
		<Dialog.Footer class="mt-8 flex justify-between gap-2">
			<Button onclick={() => closeDialog()} variant="secondary">{t('common.cancel')}</Button>
			<Button onclick={() => saveTorrent()}>{t('torrents.saveTorrent')}</Button>
		</Dialog.Footer>
	</Dialog.Content>
</Dialog.Root>
