<script lang="ts">
	import * as Sidebar from '$lib/components/ui/sidebar';
	import type { ComponentProps } from 'svelte';
	import { page } from '$app/state';
	import { t } from '$lib/i18n.svelte';

	function isRouteActive(url: string): boolean {
		const path = page.url.pathname;
		if (url.endsWith('/dashboard')) return path === url || path === `${url}/`;
		return path === url || path.startsWith(`${url}/`);
	}

	let {
		ref = $bindable(null),
		items,
		...restProps
	}: {
		items: {
			titleKey: string;
			url: string;
			// This should be `Component` after @lucide/svelte updates types
			// eslint-disable-next-line @typescript-eslint/no-explicit-any
			icon: any;
		}[];
	} & ComponentProps<typeof Sidebar.Group> = $props();
</script>

<Sidebar.Group
	{...restProps}
	bind:ref
	class="mt-auto gap-1 border-t border-sidebar-border/70 px-2 py-3"
>
	<Sidebar.GroupLabel>{t('nav.general')}</Sidebar.GroupLabel>
	<Sidebar.GroupContent>
		<Sidebar.Menu>
			{#each items as item (item.titleKey)}
				<Sidebar.MenuItem>
					<Sidebar.MenuButton size="sm" isActive={isRouteActive(item.url)}>
						{#snippet child({ props })}
							<!-- eslint-disable svelte/no-navigation-without-resolve -->
							<a href={item.url} {...props}>
								<item.icon />
								<span>{t(item.titleKey)}</span>
							</a>
							<!-- eslint-enable svelte/no-navigation-without-resolve -->
						{/snippet}
					</Sidebar.MenuButton>
				</Sidebar.MenuItem>
			{/each}
		</Sidebar.Menu>
	</Sidebar.GroupContent>
</Sidebar.Group>
