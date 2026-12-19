<script lang="ts">
	import type { PublicMovie, PublicShow } from '$lib/api/api.ts';
	import { toast } from 'svelte-sonner';
	import client from '$lib/api/index.ts';
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { getFullyQualifiedMediaName } from '$lib/utils.ts';
	import * as AlertDialog from '$lib/components/ui/alert-dialog/index.js';
	import { Checkbox } from '$lib/components/ui/checkbox/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { buttonVariants } from '$lib/components/ui/button/index.js';
	import { t } from '$lib/i18n.svelte';

	let {
		media,
		isShow
	}: {
		media: PublicMovie | PublicShow;
		isShow: boolean;
	} = $props();
	let deleteDialogOpen = $state(false);
	let deleteFilesOnDisk = $state(false);
	let deleteTorrents = $state(false);

	async function delete_movie() {
		if (!media.id) {
			toast.error(t('remove.deleteMovieFailed', { error: 'missing id' }));
			return;
		}
		const { error } = await client.DELETE('/api/v1/movies/{movie_id}', {
			params: {
				path: { movie_id: media.id },
				query: { delete_files_on_disk: deleteFilesOnDisk, delete_torrents: deleteTorrents }
			}
		});
		if (error) {
			toast.error(t('remove.deleteMovieFailed', { error: String(error.detail) }));
		} else {
			toast.success(t('remove.deleteMovieSuccess'));
			deleteDialogOpen = false;
			await goto(resolve('/dashboard/movies', {}), { invalidateAll: true });
		}
	}

	async function delete_show() {
		const { error } = await client.DELETE('/api/v1/tv/shows/{show_id}', {
			params: {
				path: { show_id: media.id! },
				query: { delete_files_on_disk: deleteFilesOnDisk, delete_torrents: deleteTorrents }
			}
		});
		if (error) {
			toast.error(t('remove.deleteShowFailed', { error: String(error.detail) }));
		} else {
			toast.success(t('remove.deleteShowSuccess'));
			deleteDialogOpen = false;
			await goto(resolve('/dashboard/tv', {}), { invalidateAll: true });
		}
	}
</script>

<AlertDialog.Root bind:open={deleteDialogOpen}>
	<AlertDialog.Trigger class={buttonVariants({ variant: 'destructive' })}>
		{t(isShow ? 'common.deleteShow' : 'common.deleteMovie')}
	</AlertDialog.Trigger>
	<AlertDialog.Content>
		<AlertDialog.Header>
			<AlertDialog.Title>
				{t('remove.title', { name: getFullyQualifiedMediaName(media) })}
			</AlertDialog.Title>
			<AlertDialog.Description>
				{t('remove.description')}
				<strong>{getFullyQualifiedMediaName(media)}</strong>.
			</AlertDialog.Description>
		</AlertDialog.Header>
		<div class="flex flex-col gap-3 py-4">
			<div class="flex items-center space-x-2">
				<Checkbox bind:checked={deleteFilesOnDisk} id="delete-files" />
				<Label
					for="delete-files"
					class="text-sm leading-none font-medium peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
				>
					{t('remove.filesDisk')}
				</Label>
			</div>
			<div class="flex items-center space-x-2">
				<Checkbox bind:checked={deleteTorrents} id="delete-torrents" />
				<Label
					for="delete-torrents"
					class="text-sm leading-none font-medium peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
				>
					{t('remove.torrents')}
				</Label>
			</div>
		</div>
		<AlertDialog.Footer>
			<AlertDialog.Cancel>{t('common.cancel')}</AlertDialog.Cancel>
			<AlertDialog.Action
				onclick={() => {
					if (isShow) {
						delete_show();
					} else delete_movie();
				}}
				class={buttonVariants({ variant: 'destructive' })}
			>
				{t('remove.delete')}
			</AlertDialog.Action>
		</AlertDialog.Footer>
	</AlertDialog.Content>
</AlertDialog.Root>
