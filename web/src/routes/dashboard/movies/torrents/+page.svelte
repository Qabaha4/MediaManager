<script lang="ts">
	import PageHeading from '$lib/components/page-heading.svelte';
	import PageHeader from '$lib/components/page-header.svelte';
	import { getFullyQualifiedMediaName } from '$lib/utils';
	import * as Accordion from '$lib/components/ui/accordion/index.js';
	import * as Card from '$lib/components/ui/card/index.js';
	import TorrentTable from '$lib/components/torrents/torrent-table.svelte';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { t } from '$lib/i18n.svelte';
</script>

<svelte:head>
	<title>{t('torrents.pageTitle')}</title>
	<meta content="View and manage movie torrent downloads in MediaManager" name="description" />
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('nav.movies'), href: resolve('/dashboard/movies', {}) },
		{ label: t('torrents.title') }
	]}
/>

<main class="page-shell">
	<PageHeading title={t('torrents.title')} />
	<Accordion.Root class="w-full" type="single">
		{#each page.data.torrents as movie (movie.movie_id)}
			<div class="py-3">
				<Card.Root>
					<Card.Header>
						<Card.Title>
							{getFullyQualifiedMediaName(movie)}
						</Card.Title>
					</Card.Header>
					<Card.Content>
						<TorrentTable isShow={false} torrents={movie.torrents} movieId={movie.movie_id} />
					</Card.Content>
				</Card.Root>
			</div>
		{:else}
			<div class="col-span-full text-center text-muted-foreground">{t('torrents.noTorrents')}</div>
		{/each}
	</Accordion.Root>
</main>
