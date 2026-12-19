<script lang="ts">
	import { Button, buttonVariants } from '$lib/components/ui/button';
	import { Label } from '$lib/components/ui/label';
	import { toast } from 'svelte-sonner';
	import * as Dialog from '$lib/components/ui/dialog';
	import * as Tooltip from '$lib/components/ui/tooltip';
	import client from '$lib/api';
	import { Checkbox } from '$lib/components/ui/checkbox';
	import { invalidateAll } from '$app/navigation';
	import { Trash2 } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';

	let {
		torrentId,
		torrentName,
		iconOnly = false
	}: { torrentId: string; torrentName: string; iconOnly?: boolean } = $props();
	let dialogueState = $state(false);
	let deleteFiles = $state(false);

	async function deleteTorrent() {
		const { error } = await client.DELETE(`/api/v1/torrent/{torrent_id}`, {
			params: {
				path: {
					torrent_id: torrentId
				},
				query: {
					delete_files: deleteFiles
				}
			}
		});
		if (error) {
			toast.error(t('common.deleteTorrentFailed', { error: String(error) }));
		} else {
			toast.success(t('common.deleteTorrentSuccess'));
			dialogueState = false;
		}
		await invalidateAll();
	}
</script>

<Dialog.Root bind:open={dialogueState}>
	{#if iconOnly}
		<Tooltip.Root>
			<Tooltip.Trigger>
				{#snippet child({ props })}
					<Dialog.Trigger
						{...props}
						class={buttonVariants({
							variant: 'destructive',
							size: 'icon',
							class: 'shrink-0 rounded-xl'
						})}
						aria-label={t('common.deleteTorrent')}
					>
						<Trash2 class="size-4" />
					</Dialog.Trigger>
				{/snippet}
			</Tooltip.Trigger>
			<Tooltip.Content side="top">{t('common.deleteTorrent')}</Tooltip.Content>
		</Tooltip.Root>
	{:else}
		<Dialog.Trigger class={buttonVariants({ variant: 'destructive' })}>
			<Trash2 class="size-4" />
			{t('common.deleteTorrent')}
		</Dialog.Trigger>
	{/if}
	<Dialog.Content>
		<Dialog.Header>
			<Dialog.Title>{t('common.deleteTorrent')}</Dialog.Title>
			<Dialog.Description>
				{t('common.deleteTorrentConfirm', { name: torrentName })}
			</Dialog.Description>
		</Dialog.Header>
		<div class="flex w-full max-w-sm items-center space-x-2">
			<Checkbox bind:checked={deleteFiles} id="delete-files" />
			<div class="flex flex-col">
				<Label for="delete-files">
					{t('common.deleteAssociatedFiles')}
					<p class="text-sm font-normal text-muted-foreground">
						{t('common.deleteAssociatedFilesNote')}
					</p>
				</Label>
			</div>
		</div>

		<Dialog.Footer>
			<Button onclick={() => (dialogueState = false)}>{t('common.cancel')}</Button>
			<Button onclick={() => deleteTorrent()} variant="destructive">
				{t('common.deleteTorrent')}
			</Button>
		</Dialog.Footer>
	</Dialog.Content>
</Dialog.Root>
