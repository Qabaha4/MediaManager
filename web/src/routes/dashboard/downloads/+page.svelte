<script lang="ts">
	import { onMount, getContext } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { Pause, Play, RefreshCw, RotateCcw, Search, X } from 'lucide-svelte';
	import PageHeader from '$lib/components/page-header.svelte';
	import PageHeading from '$lib/components/page-heading.svelte';
	import FilterSelect from '$lib/components/filter-select.svelte';
	import ActionIconButton from '$lib/components/action-icon-button.svelte';
	import client from '$lib/api';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { Switch } from '$lib/components/ui/switch/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import * as Card from '$lib/components/ui/card/index.js';
	import { getTorrentQualityLabel, getTorrentStatusLabel } from '$lib/utils';
	import DeleteTorrentDialog from '$lib/components/torrents/delete-torrent-dialog.svelte';
	import { resolve } from '$app/paths';
	import type { UserRead } from '$lib/api/api';
	import { t } from '$lib/i18n.svelte';

	type LiveTorrent = {
		id: string;
		title: string;
		status: number;
		quality: number;
		imported: boolean;
		usenet: boolean;
		hash: string;
		progress?: number | null;
		download_speed?: number | null;
		upload_speed?: number | null;
		eta_seconds?: number | null;
		downloaded_bytes?: number | null;
		total_bytes?: number | null;
		state?: string | null;
	};

	let user: () => UserRead = getContext('user');
	let torrents = $state<LiveTorrent[]>([]);
	let loading = $state(true);
	let autoRefresh = $state(true);
	let search = $state('');
	let statusFilter = $state('all');
	let qualityFilter = $state('all');
	let typeFilter = $state('all');
	let importedFilter = $state('all');
	let busyId = $state<string | null>(null);

	const qualityOptions = [1, 2, 3, 4, 5];

	const statusFilterOptions = $derived([
		{ value: 'all', label: t('downloads.statusAll') },
		{ value: 'downloading', label: t('downloads.statusDownloading') },
		{ value: 'finished', label: t('downloads.statusFinished') },
		{ value: 'paused', label: t('downloads.statusPaused') },
		{ value: 'error', label: t('downloads.statusError') }
	]);

	const qualityFilterOptions = $derived([
		{ value: 'all', label: t('downloads.qualityAll') },
		...qualityOptions.map((quality) => ({
			value: String(quality),
			label: getTorrentQualityLabel(quality)
		}))
	]);

	const typeFilterOptions = $derived([
		{ value: 'all', label: t('downloads.typeAll') },
		{ value: 'torrent', label: t('downloads.typeTorrent') },
		{ value: 'usenet', label: t('downloads.typeUsenet') }
	]);

	const importedFilterOptions = $derived([
		{ value: 'all', label: t('downloads.importedAll') },
		{ value: 'imported', label: t('downloads.importedOnly') },
		{ value: 'not-imported', label: t('downloads.importedNone') }
	]);

	function getDownloadState(t: LiveTorrent): 'downloading' | 'finished' | 'paused' | 'error' {
		const s = (t.state ?? '').toLowerCase();
		if (t.status === 3 || s.includes('error') || s.includes('missing')) return 'error';
		if (s.includes('paus') || s.includes('stopped')) return 'paused';
		if (t.status === 1 || (t.progress != null && t.progress >= 1)) return 'finished';
		return 'downloading';
	}

	const filtered = $derived.by(() => {
		const q = search.trim().toLowerCase();
		return torrents.filter((t) => {
			if (q && !t.title.toLowerCase().includes(q)) return false;
			if (statusFilter !== 'all' && getDownloadState(t) !== statusFilter) return false;
			if (qualityFilter !== 'all' && String(t.quality) !== qualityFilter) return false;
			if (typeFilter !== 'all' && (typeFilter === 'usenet') !== t.usenet) return false;
			if (importedFilter === 'imported' && !t.imported) return false;
			if (importedFilter === 'not-imported' && t.imported) return false;
			return true;
		});
	});

	const hasFilters = $derived(
		search.trim() !== '' ||
			statusFilter !== 'all' ||
			qualityFilter !== 'all' ||
			typeFilter !== 'all' ||
			importedFilter !== 'all'
	);

	function resetFilters() {
		search = '';
		statusFilter = 'all';
		qualityFilter = 'all';
		typeFilter = 'all';
		importedFilter = 'all';
	}

	function formatBytes(bytes?: number | null): string {
		if (bytes == null) return '—';
		if (bytes < 1024) return `${bytes} B`;
		if (bytes < 1024 ** 2) return `${(bytes / 1024).toFixed(1)} KB`;
		if (bytes < 1024 ** 3) return `${(bytes / 1024 ** 2).toFixed(1)} MB`;
		return `${(bytes / 1024 ** 3).toFixed(2)} GB`;
	}

	function formatSpeed(bytesPerSec?: number | null): string {
		if (bytesPerSec == null) return '—';
		return `${formatBytes(bytesPerSec)}/s`;
	}

	function formatEta(seconds?: number | null): string {
		if (seconds == null) return '—';
		if (seconds < 60) return `${seconds}s`;
		if (seconds < 3600) return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
		return `${Math.floor(seconds / 3600)}h ${Math.floor((seconds % 3600) / 60)}m`;
	}

	async function load() {
		const { data, error } = await client.GET('/api/v1/torrent/live');
		if (!error && data) torrents = data as LiveTorrent[];
		loading = false;
	}

	/** A torrent is paused when the client state says so; otherwise fall back to DB status (2 = downloading). */
	function isPaused(t: LiveTorrent): boolean {
		const s = (t.state ?? '').toLowerCase();
		if (s) return s.includes('paus') || s.includes('stopped');
		return t.status !== 2;
	}

	async function act(id: string, action: 'pause' | 'resume' | 'retry') {
		busyId = id;
		const endpoints = {
			pause: () =>
				client.POST('/api/v1/torrent/{torrent_id}/pause', { params: { path: { torrent_id: id } } }),
			resume: () =>
				client.POST('/api/v1/torrent/{torrent_id}/resume', {
					params: { path: { torrent_id: id } }
				}),
			retry: () =>
				client.POST('/api/v1/torrent/{torrent_id}/retry', { params: { path: { torrent_id: id } } })
		};
		const { error } = await endpoints[action]();
		busyId = null;
		if (error) {
			toast.error(t('downloads.actionFailed', { action }));
		} else {
			toast.success(t('downloads.actionDone', { action }));
			await load();
		}
	}

	onMount(() => {
		load();
		const interval = setInterval(() => {
			if (autoRefresh) load();
		}, 5000);
		return () => clearInterval(interval);
	});
</script>

<svelte:head>
	<title>{t('downloads.pageTitle')}</title>
	<meta content="Live download status for torrents and NZBs in MediaManager" name="description" />
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('downloads.title') }
	]}
/>
<main class="page-shell gap-4 sm:gap-6">
	<PageHeading title={t('downloads.title')} subtitle={t('downloads.subtitle')}>
		<div class="flex items-center gap-1.5">
			<Switch bind:checked={autoRefresh} id="auto-refresh" />
			<Label for="auto-refresh" class="text-xs sm:text-sm">{t('downloads.autoRefresh')}</Label>
		</div>
		<ActionIconButton
			label={t('common.refresh')}
			variant="outline"
			onclick={load}
			disabled={loading}
		>
			<RefreshCw class={loading ? 'animate-spin' : ''} />
		</ActionIconButton>
	</PageHeading>

	<div class="flex flex-wrap items-center gap-2">
		<div class="relative min-w-48 flex-1">
			<Search
				class="pointer-events-none absolute start-3.5 top-1/2 size-4 -translate-y-1/2 text-muted-foreground"
			/>
			<Input
				bind:value={search}
				type="search"
				placeholder={t('downloads.filterPlaceholder')}
				aria-label={t('downloads.filterAria')}
				class="rounded-full ps-10"
			/>
		</div>
		<FilterSelect
			bind:value={statusFilter}
			label={t('downloads.statusFilterAria')}
			options={statusFilterOptions}
			class="min-w-40"
		/>
		<FilterSelect
			bind:value={qualityFilter}
			label={t('downloads.qualityFilterAria')}
			options={qualityFilterOptions}
			class="min-w-40"
		/>
		<FilterSelect
			bind:value={typeFilter}
			label={t('downloads.typeFilterAria')}
			options={typeFilterOptions}
			class="min-w-40"
		/>
		<FilterSelect
			bind:value={importedFilter}
			label={t('downloads.importedFilterAria')}
			options={importedFilterOptions}
			class="min-w-40"
		/>
		{#if hasFilters}
			<Button variant="ghost" size="sm" class="rounded-full" onclick={resetFilters}>
				<X />
				{t('common.clear')}
			</Button>
		{/if}
		<span class="telemetry ms-auto px-1 text-muted-foreground">
			{t('page.shownOf', { shown: filtered.length, total: torrents.length })}
		</span>
	</div>

	{#if loading && torrents.length === 0}
		<p class="py-8 text-center text-sm text-muted-foreground sm:py-10">
			{t('downloads.loading')}
		</p>
	{:else if filtered.length === 0}
		<p class="py-8 text-center text-sm text-muted-foreground sm:py-10">
			{torrents.length === 0 ? t('downloads.empty') : t('downloads.noMatch')}
		</p>
	{:else}
		<div class="grid gap-2.5 sm:gap-3">
			{#each filtered as torrent (torrent.id)}
				<Card.Root class="gap-2 p-3 sm:gap-4 sm:p-4">
					<div class="flex items-start justify-between gap-x-3 gap-y-1">
						<div class="min-w-0 flex-1">
							<p
								class="truncate font-display text-[0.9rem] leading-snug font-semibold tracking-tight sm:text-[1.05rem]"
								title={torrent.title}
							>
								{torrent.title}
							</p>
							<p class="meta mt-0.5 text-[0.68rem] sm:mt-1 sm:text-xs">
								<span>{getTorrentStatusLabel(torrent.status)}</span>
								{#if torrent.state}<span>{torrent.state}</span>{/if}
								<span>{getTorrentQualityLabel(torrent.quality)}</span>
								<span class={torrent.imported ? 'text-success' : ''}>
									{torrent.imported ? t('downloads.imported') : t('downloads.notImported')}
								</span>
								{#if torrent.usenet}<span>{t('columns.usenet')}</span>{/if}
							</p>
						</div>
						{#if torrent.progress != null}
							<span class="telemetry shrink-0 text-base font-semibold text-primary sm:text-lg">
								{Math.round(torrent.progress * 100)}%
							</span>
						{/if}
					</div>

					<!-- Progress + telemetry share a line with the action buttons on
					     desktop; on phones the buttons drop to their own line and sit
					     at the inline end of the card. -->
					<div class="flex flex-col gap-2 sm:flex-row sm:items-center sm:gap-4">
						{#if torrent.progress != null}
							<div class="min-w-0 flex-1 space-y-1.5 sm:space-y-2">
								<div
									class="progress-track !h-1.5 sm:!h-2"
									role="progressbar"
									aria-valuenow={Math.round(torrent.progress * 100)}
									aria-valuemin="0"
									aria-valuemax="100"
								>
									<div
										class="progress-fill"
										style="width: {Math.round(torrent.progress * 100)}%"
									></div>
								</div>
								<div
									class="telemetry flex flex-wrap gap-x-2.5 gap-y-0.5 text-[0.65rem] text-muted-foreground sm:gap-x-4 sm:text-xs"
								>
									<span>{t('downloads.download')} {formatSpeed(torrent.download_speed)}</span>
									<span>{t('downloads.upload')} {formatSpeed(torrent.upload_speed)}</span>
									<span>{t('downloads.eta')} {formatEta(torrent.eta_seconds)}</span>
									<span
										>{formatBytes(torrent.downloaded_bytes)} / {formatBytes(
											torrent.total_bytes
										)}</span
									>
								</div>
							</div>
						{/if}

						{#if user().is_superuser}
							<div class="ms-auto mt-4 flex shrink-0 items-center gap-1.5 sm:mt-0 sm:gap-2">
								{#if isPaused(torrent)}
									<ActionIconButton
										label={t('downloads.resumeAction')}
										disabled={busyId === torrent.id}
										onclick={() => act(torrent.id, 'resume')}
										class="border-brand/40 bg-brand/10 text-primary hover:border-brand/60 hover:bg-brand/20 hover:text-primary"
									>
										<Play />
									</ActionIconButton>
								{:else}
									<ActionIconButton
										label={t('downloads.pauseAction')}
										variant="secondary"
										disabled={busyId === torrent.id}
										onclick={() => act(torrent.id, 'pause')}
									>
										<Pause />
									</ActionIconButton>
								{/if}
								<ActionIconButton
									label={t('downloads.retryAction')}
									disabled={busyId === torrent.id}
									onclick={() => act(torrent.id, 'retry')}
								>
									<RotateCcw />
								</ActionIconButton>
								<DeleteTorrentDialog torrentName={torrent.title} torrentId={torrent.id} iconOnly />
							</div>
						{/if}
					</div>
				</Card.Root>
			{/each}
		</div>
	{/if}
</main>
