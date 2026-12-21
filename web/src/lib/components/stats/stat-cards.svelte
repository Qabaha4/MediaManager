<script lang="ts">
	import Card from '$lib/components/stats/card.svelte';
	import { getContext, onMount } from 'svelte';
	import client from '$lib/api';
	import { resolve } from '$app/paths';
	import AnimatedCard from '$lib/components/stats/animated-card.svelte';
	import { ArrowUpCircle, Clapperboard, Download, ListVideo, ScanSearch, Tv } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';
	let { showCount, moviesCount }: { showCount: number; moviesCount: number } = $props();
	import { env } from '$env/dynamic/public';

	let episodeCount: Promise<number> = $state(
		client.GET('/api/v1/tv/episodes/count').then((res) => {
			return Number(res.data ?? 0);
		})
	);
	let torrentCount: Promise<number> = $state(
		client.GET('/api/v1/torrent').then((res) => {
			return res.data?.length ?? 0;
		})
	);

	type UpdateInfo = {
		installed_version: string;
		latest_version: string | null;
		update_available: boolean;
		image: string;
		url: string;
	};

	let updateInfo = $state<UpdateInfo | null>(null);

	function formatVersion(version: string): string {
		return /^\d+\.\d+\.\d+$/.test(version) ? `v${version}` : version;
	}

	let importablesShows: () => [] = getContext('importableShows');
	let importablesMovies: () => [] = getContext('importableMovies');

	onMount(async () => {
		try {
			const apiBase = env.PUBLIC_API_URL ?? '';
			const response = await fetch(`${apiBase}/api/v1/update`, { credentials: 'include' });
			if (response.ok) updateInfo = await response.json();
		} catch {
			// Update checks are best-effort; the dashboard should never break because of them.
		}
	});
</script>

<div class="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">
	<div class="min-w-0">
		<AnimatedCard
			title={t('stats.tvShows')}
			footer={t('stats.showsFooter')}
			number={showCount}
			icon={Tv}
		></AnimatedCard>
	</div>
	<div class="min-w-0">
		{#await episodeCount then episodes}
			<AnimatedCard
				title={t('stats.episodes')}
				footer={t('stats.episodesFooter')}
				number={episodes}
				icon={ListVideo}
			></AnimatedCard>
		{/await}
	</div>
	<div class="min-w-0">
		<AnimatedCard
			title={t('stats.movies')}
			footer={t('stats.moviesFooter')}
			number={moviesCount}
			icon={Clapperboard}
		></AnimatedCard>
	</div>
	<div class="min-w-0">
		{#await torrentCount then torrent}
			<AnimatedCard
				title={t('stats.torrents')}
				footer={t('stats.torrentsFooter')}
				number={torrent}
				icon={Download}
			></AnimatedCard>
		{/await}
	</div>
	{#if importablesShows().length > 0}
		<div class="min-w-0">
			<Card title={t('stats.detectedShows')} footer={t('stats.readyToImport')} icon={ScanSearch}>
				<a
					rel="external"
					target="_blank"
					href={resolve('/dashboard/tv/', {})}
					class="text-brand hover:underline"
				>
					{importablesShows().length}
				</a>
			</Card>
		</div>
	{/if}
	{#if importablesMovies().length > 0}
		<div class="min-w-0">
			<Card title={t('stats.detectedMovies')} footer={t('stats.readyToImport')} icon={ScanSearch}>
				<a
					rel="external"
					target="_blank"
					href={resolve('/dashboard/movies/', {})}
					class="text-brand hover:underline"
				>
					{importablesMovies().length}
				</a>
			</Card>
		</div>
	{/if}
	{#if updateInfo?.update_available && updateInfo.latest_version}
		<div class="min-w-0">
			<Card
				title={t('stats.newVersion')}
				footer={`ghcr.io/${updateInfo.image}:latest`}
				icon={ArrowUpCircle}
				valueClass="text-base leading-snug font-semibold tracking-tight sm:text-lg"
				footerClass="font-mono text-[0.68rem] break-all"
			>
				<a
					rel="external"
					target="_blank"
					href={updateInfo.url}
					class="text-brand hover:underline"
					title={`${updateInfo.installed_version} → ${updateInfo.latest_version}`}
				>
					<span dir="ltr" class="inline-block break-words">
						{formatVersion(updateInfo.installed_version)} →
						{formatVersion(updateInfo.latest_version)}
					</span>
				</a>
			</Card>
		</div>
	{/if}
</div>
