<script lang="ts">
	import * as Card from '$lib/components/ui/card/index.js';
	import { t } from '$lib/i18n.svelte';

	type StatItem = {
		year?: number | null;
		library?: string;
		ended?: boolean;
	};

	let { movies = [], shows = [] }: { movies?: StatItem[]; shows?: StatItem[] } = $props();

	function counts<T>(items: T[], key: (item: T) => string): { label: string; count: number }[] {
		const map: Record<string, number> = {};
		for (const item of items) {
			const label = key(item);
			map[label] = (map[label] ?? 0) + 1;
		}
		return Object.entries(map)
			.map(([label, count]) => ({ label, count }))
			.sort((a, b) => b.count - a.count);
	}

	const byDecade = $derived(
		counts(movies, (m) => (m.year ? `${Math.floor(m.year / 10) * 10}s` : 'Unknown')).sort((a, b) =>
			a.label.localeCompare(b.label)
		)
	);
	const byLibrary = $derived(counts([...movies, ...shows], (m) => m.library || 'Default'));
	const ongoing = $derived(shows.filter((s) => !s.ended).length);
	const ended = $derived(shows.filter((s) => s.ended).length);
	const maxFor = (rows: { count: number }[]) => Math.max(1, ...rows.map((r) => r.count));
</script>

{#if movies.length > 0 || shows.length > 0}
	<section class="grid gap-4 md:grid-cols-3" aria-label={t('libstats.aria')}>
		<Card.Root class="p-5">
			<div class="mb-4 flex items-baseline justify-between gap-3">
				<h3 class="font-display text-base font-semibold tracking-tight">
					{t('libstats.moviesByDecade')}
				</h3>
				<span class="telemetry text-muted-foreground">{movies.length}</span>
			</div>
			{#if byDecade.length === 0}
				<p class="text-sm text-muted-foreground">{t('libstats.noMoviesYet')}</p>
			{:else}
				<div class="space-y-2.5">
					{#each byDecade as row (row.label)}
						<div class="flex items-center gap-3 text-xs">
							<span class="w-12 shrink-0 text-muted-foreground">{row.label}</span>
							<div class="progress-track flex-1">
								<div
									class="progress-fill"
									style="width: {Math.round((row.count / maxFor(byDecade)) * 100)}%"
								></div>
							</div>
							<span class="telemetry w-6 text-end text-foreground">{row.count}</span>
						</div>
					{/each}
				</div>
			{/if}
		</Card.Root>

		<Card.Root class="p-5">
			<div class="mb-4 flex items-baseline justify-between gap-3">
				<h3 class="font-display text-base font-semibold tracking-tight">{t('libstats.tvShows')}</h3>
				<span class="telemetry text-muted-foreground">{shows.length}</span>
			</div>
			{#if shows.length === 0}
				<p class="text-sm text-muted-foreground">{t('libstats.noTvShowsYet')}</p>
			{:else}
				<div class="space-y-2.5 text-xs">
					<div class="flex items-center gap-3">
						<span class="w-14 shrink-0 text-muted-foreground">{t('libstats.ongoing')}</span>
						<div class="progress-track flex-1">
							<div
								class="progress-fill"
								style="width: {Math.round((ongoing / Math.max(1, shows.length)) * 100)}%"
							></div>
						</div>
						<span class="telemetry w-6 text-end text-foreground">{ongoing}</span>
					</div>
					<div class="flex items-center gap-3">
						<span class="w-14 shrink-0 text-muted-foreground">{t('libstats.ended')}</span>
						<div class="progress-track flex-1">
							<div
								class="progress-fill !bg-info"
								style="width: {Math.round((ended / Math.max(1, shows.length)) * 100)}%"
							></div>
						</div>
						<span class="telemetry w-6 text-end text-foreground">{ended}</span>
					</div>
				</div>
			{/if}
		</Card.Root>

		<Card.Root class="p-5">
			<div class="mb-4 flex items-baseline justify-between gap-3">
				<h3 class="font-display text-base font-semibold tracking-tight">
					{t('libstats.byLibrary')}
				</h3>
				<span class="telemetry text-muted-foreground">{movies.length + shows.length}</span>
			</div>
			{#if byLibrary.length === 0}
				<p class="text-sm text-muted-foreground">{t('libstats.nothingHere')}</p>
			{:else}
				<div class="space-y-2.5">
					{#each byLibrary as row (row.label)}
						<div class="flex items-center gap-3 text-xs">
							<span class="w-24 shrink-0 truncate text-muted-foreground" title={row.label}>
								{row.label}
							</span>
							<div class="progress-track flex-1">
								<div
									class="progress-fill"
									style="width: {Math.round((row.count / maxFor(byLibrary)) * 100)}%"
								></div>
							</div>
							<span class="telemetry w-6 text-end text-foreground">{row.count}</span>
						</div>
					{/each}
				</div>
			{/if}
		</Card.Root>
	</section>
{/if}
