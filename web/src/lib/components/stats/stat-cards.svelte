<script lang="ts">
	import Card from '$lib/components/stats/card.svelte';
	import { getContext, onMount } from 'svelte';
	import client from '$lib/api';
	import { isSemver, semverIsGreater } from '$lib/utils.ts';
	import { resolve } from '$app/paths';
	import AnimatedCard from '$lib/components/stats/animated-card.svelte';
	import { ArrowUpCircle, Clapperboard, Download, ListVideo, ScanSearch, Tv } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';
	let { showCount, moviesCount }: { showCount: number; moviesCount: number } = $props();
	import { PUBLIC_VERSION } from '$env/static/public';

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

	let installedVersion: string | undefined = PUBLIC_VERSION.replace(/v*/, '');
	let releaseUrl: string | null = $state(null);
	let newestVersion: string | null = $state(null);

	let importablesShows: () => [] = getContext('importableShows');
	let importablesMovies: () => [] = getContext('importableMovies');

	onMount(async () => {
		let releases = await fetch('https://api.github.com/repos/maxdorninger/mediamanager/releases');
		if (releases.ok) {
			let latestRelease = await releases.json().then((x) => x[0]);
			newestVersion = latestRelease.tag_name.toString().replace(/v*/, '');
			releaseUrl = latestRelease.html_url;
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
			<Card
				title={t('stats.detectedShows')}
				footer={t('stats.readyToImport')}
				icon={ScanSearch}
			>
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
			<Card
				title={t('stats.detectedMovies')}
				footer={t('stats.readyToImport')}
				icon={ScanSearch}
			>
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
	<div class="min-w-0">
		{#if semverIsGreater(newestVersion ?? '', installedVersion ?? '') || !isSemver(installedVersion ?? '')}
			<Card
				title={t('stats.newVersion')}
				footer={t('stats.newVersionFooter')}
				icon={ArrowUpCircle}
			>
				<a
					rel="external"
					target="_blank"
					href={releaseUrl ?? 'https://github.com/maxdorninger/MediaManager/releases'}
					class="text-brand hover:underline"
				>
					{isSemver(installedVersion ?? '') ? 'v' : ''}{installedVersion} → v{newestVersion}
				</a>
			</Card>
		{/if}
	</div>
</div>
