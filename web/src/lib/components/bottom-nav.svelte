<script lang="ts">
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { Clapperboard, Download, Home, Settings, Tv } from 'lucide-svelte';
	import { t } from '$lib/i18n.svelte';

	const items = [
		{ labelKey: 'nav.home', href: resolve('/dashboard', {}), icon: Home, match: '/dashboard' },
		{ labelKey: 'nav.tv', href: resolve('/dashboard/tv', {}), icon: Tv, match: '/dashboard/tv' },
		{
			labelKey: 'nav.movies',
			href: resolve('/dashboard/movies', {}),
			icon: Clapperboard,
			match: '/dashboard/movies'
		},
		{
			labelKey: 'nav.downloads',
			href: resolve('/dashboard/downloads', {}),
			icon: Download,
			match: '/dashboard/downloads'
		},
		{
			labelKey: 'nav.settings',
			href: resolve('/dashboard/settings', {}),
			icon: Settings,
			match: '/dashboard/settings'
		}
	];

	function isActive(match: string): boolean {
		// page.url includes the deployment base path (e.g. /web), so compare by suffix/segment.
		const path = page.url.pathname.replace(/\/$/, '') || '/';
		if (match === '/dashboard') return path === match || path.endsWith(match);
		return path === match || path.endsWith(match) || path.includes(`${match}/`);
	}
</script>

<nav
	aria-label={t('nav.mobileNavigation')}
	class="fixed right-[max(0.75rem,env(safe-area-inset-right))] bottom-0 left-[max(0.75rem,env(safe-area-inset-left))] z-40 pb-[max(0.65rem,env(safe-area-inset-bottom))] md:hidden"
>
	<div
		class="grid grid-cols-5 gap-1 rounded-[1.35rem] border border-border/70 bg-card p-1.5 shadow-[0_24px_50px_-20px_oklch(0_0_0/0.65),inset_0_1px_0_oklch(1_0_0/0.06)]"
	>
		{#each items as item (item.labelKey)}
			{@const active = isActive(item.match)}
			<!-- eslint-disable svelte/no-navigation-without-resolve -->
			<a
				href={item.href}
				class="relative flex min-h-12 flex-col items-center justify-center gap-0.5 rounded-2xl px-1 py-1.5 text-[10px] transition-[background-color,color,transform] duration-200 active:scale-95 {active
					? 'bg-brand/10 font-semibold text-primary'
					: 'text-muted-foreground hover:text-foreground'}"
				aria-current={active ? 'page' : undefined}
			>
				<item.icon
					class="size-[18px] transition-transform duration-300 {active ? 'scale-110' : ''}"
				/>
				<span class="truncate">{t(item.labelKey)}</span>
			</a>
			<!-- eslint-enable svelte/no-navigation-without-resolve -->
		{/each}
	</div>
</nav>
