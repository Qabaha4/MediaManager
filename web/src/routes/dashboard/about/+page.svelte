<script lang="ts">
	import PageHeader from '$lib/components/page-header.svelte';
	import { resolve } from '$app/paths';
	import logo from '$lib/images/logo.svg';
	import { PUBLIC_VERSION } from '$env/static/public';
	import { ArrowUpRight, BookOpen, Github, Heart, LifeBuoy, Sparkles } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';

	const actions = $derived([
		{
			title: t('about.support'),
			description: t('about.supportDesc'),
			href: 'https://github.com/Qabaha4/MediaManager/issues',
			icon: LifeBuoy
		},
		{
			title: t('about.donate'),
			description: t('about.donateDesc'),
			href: 'https://github.com/sponsors/maxdorninger',
			icon: Heart
		},
		{
			title: t('about.docs'),
			description: t('about.docsDesc'),
			href: 'https://maxdorninger.github.io/MediaManager/',
			icon: BookOpen
		},
		{
			title: t('about.source'),
			description: t('about.sourceDesc'),
			href: 'https://github.com/Qabaha4/MediaManager',
			secondaryLabel: t('about.mainSource'),
			secondaryHref: 'https://github.com/maxdorninger/MediaManager',
			icon: Github
		}
	]);

	const sponsors = [
		{
			name: 'Aljaž Mur Eržen',
			href: 'https://fosstodon.org/@aljazmerzen',
			img: 'https://github.com/aljazerzen.png'
		},
		{
			name: 'Luis Rodriguez',
			href: 'https://github.com/ldrrp',
			img: 'https://github.com/ldrrp.png'
		},
		{
			name: 'Brandon P.',
			href: 'https://github.com/brandon-dacrib',
			img: 'https://github.com/brandon-dacrib.png'
		},
		{ name: 'SeimusS', href: 'https://github.com/SeimusS', img: 'https://github.com/SeimusS.png' },
		{
			name: 'HadrienKerlero',
			href: 'https://github.com/HadrienKerlero',
			img: 'https://github.com/HadrienKerlero.png'
		},
		{
			name: 'keyxmakerx',
			href: 'https://github.com/keyxmakerx',
			img: 'https://github.com/keyxmakerx.png'
		},
		{
			name: 'LITUATUI',
			href: 'https://github.com/LITUATUI',
			img: 'https://github.com/LITUATUI.png'
		},
		{
			name: 'Seferino',
			href: 'https://github.com/seferino-fernandez',
			img: 'https://github.com/seferino-fernandez.png'
		},
		{
			name: 'Nicolas',
			href: 'https://buymeacoffee.com/maxdorninger',
			img: 'https://cdn.buymeacoffee.com/uploads/profile_pictures/default/v2/B6CDBD/NI.png'
		},
		{
			name: 'Josh',
			href: 'https://buymeacoffee.com/maxdorninger',
			img: 'https://cdn.buymeacoffee.com/uploads/profile_pictures/default/v2/DEBBB9/JO.png'
		},
		{
			name: 'PuppiestDoggo',
			href: 'https://github.com/PuppiestDoggo',
			img: 'https://github.com/PuppiestDoggo.png'
		},
		{
			name: 'syn',
			href: 'https://github.com/HadrienKerlero',
			img: 'https://avatars.githubusercontent.com/u/5546622'
		}
	];
</script>

<svelte:head>
	<title>{t('about.pageTitle')}</title>
	<meta content={t('about.metaDesc')} name="description" />
</svelte:head>

<PageHeader
	crumbs={[{ label: t('nav.home'), href: resolve('/dashboard', {}) }, { label: t('nav.about') }]}
/>

<main class="page-shell items-center">
	<!-- Hero -->
	<section class="flex flex-col items-center pt-4 text-center sm:pt-8">
		<div class="relative">
			<div
				class="absolute inset-0 -z-10 scale-150 rounded-full bg-[radial-gradient(closest-side,color-mix(in_oklch,var(--foreground)_14%,transparent),transparent)]"
				aria-hidden="true"
			></div>
			<img alt="Media Manager Logo" class="h-24 w-24 sm:h-28 sm:w-28" src={logo} />
		</div>
		<h1 class="page-title mt-6">MediaManager</h1>
		<p class="mt-3 max-w-2xl text-pretty text-muted-foreground sm:text-lg">
			{t('about.tagline')}
		</p>
		<div class="mt-5 flex flex-wrap items-center justify-center gap-2 text-sm">
			<span class="rounded-full border px-3 py-1 font-medium">
				{t('about.version', { version: PUBLIC_VERSION })}
			</span>
			<span
				class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-muted-foreground"
			>
				<Sparkles class="size-3.5" />
				{t('about.smartPvr')}
			</span>
		</div>
	</section>

	<!-- Support / Donate / Docs / Source -->
	<section
		class="grid w-full max-w-5xl gap-3 sm:grid-cols-2 sm:gap-4 lg:grid-cols-4"
		aria-label={t('about.supportAria')}
	>
		{#each actions as action (action.title)}
			<div
				class="group relative rounded-2xl border bg-card p-5 shadow-sm transition-[translate,box-shadow,border-color] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] focus-within:ring-2 focus-within:ring-ring hover:-translate-y-1 hover:shadow-lg hover:ring-2 hover:ring-ring/60"
			>
				<div class="flex items-start justify-between">
					<span
						class="flex size-11 items-center justify-center rounded-xl bg-secondary text-secondary-foreground transition-transform duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] group-hover:scale-105"
					>
						<action.icon class="size-5" />
					</span>
					<ArrowUpRight
						class="size-4 text-muted-foreground transition-transform duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] group-hover:-translate-y-0.5 rtl:-scale-x-100"
					/>
				</div>
				<h2 class="mt-4 font-semibold">
					<a
						href={action.href}
						target="_blank"
						rel="external noreferrer"
						class="after:absolute after:inset-0 focus-visible:outline-none"
					>
						{action.title}
					</a>
				</h2>
				<p class="mt-1 text-sm text-pretty text-muted-foreground">{action.description}</p>
				{#if action.secondaryHref}
					<a
						href={action.secondaryHref}
						target="_blank"
						rel="external noreferrer"
						class="relative z-10 mt-3 inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline focus-visible:outline-none"
					>
						<Github class="size-3.5" />
						{action.secondaryLabel}
						<ArrowUpRight class="size-3 rtl:-scale-x-100" />
					</a>
				{/if}
			</div>
		{/each}
	</section>

	<!-- Developers -->
	<section class="w-full max-w-3xl space-y-5" aria-label={t('about.developers')}>
		<h2 class="text-center text-2xl font-semibold tracking-tight sm:text-3xl">
			{t('about.developers')}
		</h2>
		<div class="grid gap-3 sm:grid-cols-2 sm:gap-4">
			<div
				class="group relative overflow-hidden rounded-2xl border border-brand/30 bg-card p-5 text-start shadow-sm transition-[translate,box-shadow,border-color] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] hover:-translate-y-1 hover:border-brand/55 hover:shadow-[0_20px_45px_-26px_var(--brand)]"
			>
				<div
					class="pointer-events-none absolute -end-12 -top-12 size-36 rounded-full bg-brand/15 blur-2xl transition-opacity duration-500 group-hover:opacity-100"
					aria-hidden="true"
				></div>
				<div class="relative flex items-center gap-3">
					<img
						alt="Qabaha4"
						src="https://github.com/Qabaha4.png"
						width="48"
						height="48"
						loading="lazy"
						class="size-12 rounded-2xl object-cover ring-2 ring-brand/35"
					/>
					<div class="min-w-0">
						<div class="flex flex-wrap items-center gap-2">
							<h3 class="font-display text-base font-semibold">Qabaha4</h3>
							<span
								class="rounded-full bg-brand/15 px-2 py-0.5 text-[0.65rem] font-semibold text-primary ring-1 ring-brand/30"
							>
								{t('about.currentDeveloper')}
							</span>
						</div>
						<a
							href="https://github.com/Qabaha4"
							target="_blank"
							rel="noreferrer"
							dir="ltr"
							class="telemetry mt-1 inline-flex items-center gap-1 text-xs text-muted-foreground transition-colors hover:text-primary"
						>
							@Qabaha4
							<ArrowUpRight class="size-3 rtl:-scale-x-100" />
						</a>
					</div>
				</div>
				<p class="relative mt-3 text-sm text-pretty text-muted-foreground">
					{t('about.currentDeveloperDesc')}
				</p>
				<a
					href="https://github.com/Qabaha4/MediaManager"
					target="_blank"
					rel="noreferrer"
					class="relative mt-3 inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline"
				>
					<Github class="size-3.5" />
					{t('about.forkRepo')}
					<ArrowUpRight class="size-3 rtl:-scale-x-100" />
				</a>
			</div>
			<div
				class="group relative overflow-hidden rounded-2xl border bg-card p-5 text-start shadow-sm transition-[translate,box-shadow,border-color] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] hover:-translate-y-1 hover:border-brand/40 hover:shadow-lg"
			>
				<div class="flex items-center gap-3">
					<img
						alt="Maximilian Dorninger"
						src="https://github.com/maxdorninger.png"
						width="48"
						height="48"
						loading="lazy"
						class="size-12 rounded-2xl object-cover ring-2 ring-border"
					/>
					<div class="min-w-0">
						<div class="flex flex-wrap items-center gap-2">
							<h3 class="font-display text-base font-semibold">Maximilian Dorninger</h3>
							<span
								class="rounded-full bg-muted px-2 py-0.5 text-[0.65rem] font-semibold text-muted-foreground ring-1 ring-border"
							>
								{t('about.originalCreator')}
							</span>
						</div>
						<a
							href="https://github.com/maxdorninger"
							target="_blank"
							rel="noreferrer"
							dir="ltr"
							class="telemetry mt-1 inline-flex items-center gap-1 text-xs text-muted-foreground transition-colors hover:text-primary"
						>
							@maxdorninger
							<ArrowUpRight class="size-3 rtl:-scale-x-100" />
						</a>
					</div>
				</div>
				<p class="mt-3 text-sm text-pretty text-muted-foreground">
					{t('about.originalCreatorDesc')}
				</p>
				<a
					href="https://github.com/maxdorninger/MediaManager"
					target="_blank"
					rel="noreferrer"
					class="mt-3 inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline"
				>
					<Github class="size-3.5" />
					{t('about.originalRepo')}
					<ArrowUpRight class="size-3 rtl:-scale-x-100" />
				</a>
			</div>
		</div>
	</section>

	<!-- Made by credit -->
	<section class="flex w-full max-w-2xl flex-col items-center gap-4 text-center">
		<h2 class="text-2xl font-semibold tracking-tight sm:text-3xl">
			{t('about.madeWith')}
			<Heart class="inline size-6 fill-current align-[-3px] text-destructive" />
			{t('about.madeBy')}
		</h2>
	</section>

	<!-- Sponsors wall -->
	<section class="flex w-full max-w-3xl flex-col items-center gap-5 text-center">
		<h2 class="text-2xl font-semibold tracking-tight sm:text-3xl">
			{t('about.awesomeSponsors')}
		</h2>
		<div class="flex flex-wrap items-center justify-center gap-3">
			{#each sponsors as sponsor (sponsor.name + sponsor.img)}
				<a
					href={sponsor.href}
					target="_blank"
					rel="external noreferrer"
					title={sponsor.name}
					class="transition-[translate,scale,filter] duration-500 ease-[cubic-bezier(0.22,1,0.36,1)] hover:-translate-y-1 hover:scale-105 focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none"
				>
					<img
						alt={sponsor.name}
						src={sponsor.img}
						width="80"
						height="80"
						loading="lazy"
						class="size-16 rounded-2xl object-cover ring-1 ring-border sm:size-20"
					/>
				</a>
			{/each}
		</div>
		<p class="text-sm text-muted-foreground">
			{t('about.thanks')}
		</p>
	</section>

	<!-- Metadata sources -->
	<section class="w-full max-w-3xl space-y-4">
		<h2 class="text-center text-2xl font-semibold tracking-tight sm:text-3xl">
			{t('about.metadataSources')}
		</h2>
		<div class="grid gap-3 sm:grid-cols-2">
			<a
				href="https://www.themoviedb.org/"
				target="_blank"
				rel="noreferrer"
				class="group flex items-center gap-4 rounded-2xl border bg-card p-4 shadow-sm transition hover:shadow-md"
			>
				<img
					alt="TMDB Logo"
					class="h-auto w-16 shrink-0 sm:w-20"
					src="https://www.themoviedb.org/assets/2/v4/logos/v2/blue_square_2-d537fb228cf3ded904ef09b136fe3fec72548ebc1fea3fbbd1ad9e36364db38b.svg"
				/>
				<span class="text-sm text-muted-foreground group-hover:text-foreground">
					{t('about.tmdbDesc')}
				</span>
			</a>
			<a
				href="https://thetvdb.com/subscribe"
				target="_blank"
				rel="noreferrer"
				class="group flex items-center gap-4 rounded-2xl border bg-card p-4 shadow-sm transition hover:shadow-md"
			>
				<img
					alt="TheTVDB Logo"
					class="h-auto w-16 shrink-0 sm:w-20"
					src="https://www.thetvdb.com/images/attribution/logo2.png"
				/>
				<span class="text-sm text-muted-foreground group-hover:text-foreground">
					{t('about.tvdbDesc')}
				</span>
			</a>
		</div>
	</section>

	<footer class="flex flex-col items-center gap-3 pb-4 text-center">
		<a href="https://www.digitalocean.com/" target="_blank" rel="noreferrer">
			<img
				src="https://opensource.nyc3.cdn.digitaloceanspaces.com/attribution/assets/PoweredByDO/DO_Powered_by_Badge_blue.svg"
				width="201"
				alt="Powered by DigitalOcean"
			/>
		</a>
		<p class="text-xs text-muted-foreground">{t('about.footer')}</p>
	</footer>
</main>
