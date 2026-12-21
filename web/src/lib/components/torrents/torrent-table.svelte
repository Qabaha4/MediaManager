<script lang="ts">
	import {
		convertTorrentSeasonRangeToIntegerRange,
		convertTorrentEpisodeRangeToIntegerRange,
		getTorrentQualityLabel,
		getTorrentStatusLabel,
		getTorrentStatusString
	} from '$lib/utils.js';
	import CheckmarkX from '$lib/components/checkmark-x.svelte';
	import * as Table from '$lib/components/ui/table';
	import type { MovieTorrent, RichSeasonTorrent, UserRead } from '$lib/api/api';
	import { getContext } from 'svelte';
	import client from '$lib/api';
	import { toast } from 'svelte-sonner';
	import DeleteTorrentDialog from '$lib/components/torrents/delete-torrent-dialog.svelte';
	import EditTorrentDialog from '$lib/components/torrents/edit-torrent-dialog.svelte';
	import ActionIconButton from '$lib/components/action-icon-button.svelte';
	import { RotateCcw } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';
	import { invalidateAll } from '$app/navigation';
	import { resolve } from '$app/paths';
	let {
		torrents,
		isShow = true,
		showId,
		movieId
	}: {
		torrents: MovieTorrent[] | RichSeasonTorrent[];
		isShow: boolean;
		showId?: string;
		movieId?: string;
	} = $props();

	let user: () => UserRead = getContext('user');

	async function retryTorrentDownload(torrent: MovieTorrent | RichSeasonTorrent) {
		console.log(`Retrying download for torrent ${torrent.torrent_title}`);
		const { error } = await client.POST('/api/v1/torrent/{torrent_id}/retry', {
			params: {
				path: {
					torrent_id: torrent.torrent_id!
				}
			}
		});
		if (error) {
			toast.error(t('torrents.retryFailed', { error: String(error) }));
		} else {
			console.log(`Successfully retried download for torrent ${torrent.torrent_title}`);
			toast.success(t('torrents.tryingDownload'));
		}
		await invalidateAll();
	}
</script>

<Table.Root class={isShow ? 'min-w-[56rem]' : 'min-w-[44rem]'}>
	<Table.Caption>{t('torrents.tableCaption')}</Table.Caption>
	<Table.Header>
		<Table.Row>
			<Table.Head>{t('torrents.name')}</Table.Head>
			{#if isShow}
				<Table.Head>{t('torrents.seasons')}</Table.Head>
				<Table.Head>{t('torrents.episodes')}</Table.Head>
			{/if}
			<Table.Head>{t('torrents.status')}</Table.Head>
			<Table.Head>{t('torrents.quality')}</Table.Head>
			<Table.Head>{t('torrents.filePathSuffix')}</Table.Head>
			<Table.Head>{t('torrents.imported')}</Table.Head>
			{#if user().is_superuser}
				<Table.Head>{t('torrents.actions')}</Table.Head>
			{/if}
		</Table.Row>
	</Table.Header>
	<Table.Body>
		{#each torrents as torrent (torrent.torrent_id)}
			<Table.Row>
				<Table.Cell class="max-w-[24rem] min-w-[14rem] font-medium break-words whitespace-normal">
					{#if isShow && showId}
						<a
							href={resolve('/dashboard/tv/[showId]', { showId })}
							class="text-primary hover:underline"
						>
							{torrent.torrent_title}
						</a>
					{:else if !isShow && movieId}
						<a
							href={resolve('/dashboard/movies/[movieId]', { movieId })}
							class="text-primary hover:underline"
						>
							{torrent.torrent_title}
						</a>
					{:else}
						{torrent.torrent_title}
					{/if}
				</Table.Cell>
				{#if isShow}
					<Table.Cell class="whitespace-nowrap">
						{convertTorrentSeasonRangeToIntegerRange((torrent as RichSeasonTorrent).seasons!)}
					</Table.Cell>
					<Table.Cell class="whitespace-nowrap">
						{convertTorrentEpisodeRangeToIntegerRange((torrent as RichSeasonTorrent).episodes!)}
					</Table.Cell>
				{/if}
				<Table.Cell class="whitespace-nowrap">
					{getTorrentStatusLabel(torrent.status)}
				</Table.Cell>
				<Table.Cell class="font-medium whitespace-nowrap">
					{getTorrentQualityLabel(torrent.quality)}
				</Table.Cell>
				<Table.Cell class="whitespace-nowrap">
					{torrent.file_path_suffix}
				</Table.Cell>
				<Table.Cell class="whitespace-nowrap">
					<CheckmarkX state={torrent.imported} />
				</Table.Cell>
				{#if user().is_superuser}
					<Table.Cell class="whitespace-nowrap">
						<div class="flex flex-nowrap items-center justify-end gap-1.5">
							{#if 'finished' !== getTorrentStatusString(torrent.status)}
								<ActionIconButton
									label={t('torrents.retryDownload')}
									variant="secondary"
									onclick={() => retryTorrentDownload(torrent)}
								>
									<RotateCcw />
								</ActionIconButton>
							{/if}
							<DeleteTorrentDialog
								torrentName={torrent.torrent_title}
								torrentId={torrent.torrent_id!}
								iconOnly
							/>
							<EditTorrentDialog {torrent} iconOnly />
						</div>
					</Table.Cell>
				{/if}
			</Table.Row>
		{/each}
	</Table.Body>
</Table.Root>
