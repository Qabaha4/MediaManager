<script lang="ts" module>
	import { Bell, Clapperboard, Download, Home, Info, Settings, TvIcon } from 'lucide-svelte';
	import { resolve } from '$app/paths';

	import { PUBLIC_VERSION } from '$env/static/public';

	const data = {
		navMain: [
			{
				titleKey: 'nav.dashboard',
				url: resolve('/dashboard', {}),
				icon: Home,
				isActive: true
			},
			{
				titleKey: 'nav.tv',
				url: resolve('/dashboard/tv', {}),
				icon: TvIcon,
				isActive: true,
				items: [
					{
						titleKey: 'nav.myTvShows',
						url: resolve('/dashboard/tv', {})
					},
					{
						titleKey: 'nav.addShow',
						url: resolve('/dashboard/tv/add-show', {})
					},
					{
						titleKey: 'nav.torrents',
						url: resolve('/dashboard/tv/torrents', {})
					}
				]
			},
			{
				titleKey: 'nav.movies',
				url: resolve('/dashboard/movies', {}),
				icon: Clapperboard,
				isActive: true,
				items: [
					{
						titleKey: 'nav.myMovies',
						url: resolve('/dashboard/movies', {})
					},
					{
						titleKey: 'nav.addMovie',
						url: resolve('/dashboard/movies/add-movie', {})
					},
					{
						titleKey: 'nav.torrents',
						url: resolve('/dashboard/movies/torrents', {})
					}
				]
			},
			{
				titleKey: 'nav.downloads',
				url: resolve('/dashboard/downloads', {}),
				icon: Download,
				isActive: true
			}
		],
		navSecondary: [
			{
				titleKey: 'nav.notifications',
				url: resolve('/dashboard/notifications', {}),
				icon: Bell
			},
			{
				titleKey: 'nav.settings',
				url: resolve('/dashboard/settings', {}),
				icon: Settings
			},
			{
				titleKey: 'nav.about',
				url: resolve('/dashboard/about', {}),
				icon: Info
			}
		]
	};
</script>

<script lang="ts">
	import NavMain from '$lib/components/nav/nav-main.svelte';
	import NavSecondary from '$lib/components/nav/nav-secondary.svelte';
	import NavUser from '$lib/components/nav/nav-user.svelte';
	import ThemeToggle from '$lib/components/theme-toggle.svelte';
	import LanguageSwitcher from '$lib/components/language-switcher.svelte';
	import * as Sidebar from '$lib/components/ui/sidebar';
	import type { ComponentProps } from 'svelte';
	import logo from '$lib/images/logo.svg';
	import { getDirection } from '$lib/i18n.svelte';

	let { ref = $bindable(null), ...restProps }: ComponentProps<typeof Sidebar.Root> = $props();

	/** The sidebar docks to the reading-direction edge: left in LTR, right in RTL. */
	let side = $derived(getDirection() === 'rtl' ? ('right' as const) : ('left' as const));
</script>

<Sidebar.Root {...restProps} bind:ref variant="inset" {side}>
	<Sidebar.Header class="p-3 pb-2">
		<Sidebar.Menu>
			<Sidebar.MenuItem>
				<Sidebar.MenuButton
					size="lg"
					class="h-14 gap-3 rounded-2xl px-2 hover:bg-sidebar-accent/60"
				>
					{#snippet child({ props })}
						<a href={resolve('/dashboard', {})} {...props}>
							<span class="sidebar-brand-mark">
								<img class="size-8 rounded-xl drop-shadow-sm" src={logo} alt="" />
							</span>
							<span class="grid min-w-0 flex-1 text-start leading-tight">
								<span class="truncate font-display text-[1.05rem] font-bold tracking-[-0.025em]">
									MediaManager
								</span>
								<span
									class="telemetry flex items-center gap-1.5 truncate text-[0.68rem] text-muted-foreground"
								>
									<span
										class="size-1.5 shrink-0 rounded-full bg-success shadow-[0_0_8px_var(--success)]"
									></span>
									v{PUBLIC_VERSION}
								</span>
							</span>
						</a>
					{/snippet}
				</Sidebar.MenuButton>
			</Sidebar.MenuItem>
		</Sidebar.Menu>
	</Sidebar.Header>
	<Sidebar.Content class="gap-2 px-2">
		<NavMain items={data.navMain} />
		<!--  <NavProjects projects={data.projects}/> -->
		<NavSecondary items={data.navSecondary} />
	</Sidebar.Content>
	<Sidebar.Footer class="flex flex-col gap-2 p-3">
		<div class="flex items-center gap-2">
			<div class="min-w-0 flex-1">
				<LanguageSwitcher compact />
			</div>
			<ThemeToggle />
		</div>
		<NavUser />
	</Sidebar.Footer>
</Sidebar.Root>
