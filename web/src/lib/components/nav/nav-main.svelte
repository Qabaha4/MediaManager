<script lang="ts">
	import * as Collapsible from '$lib/components/ui/collapsible';
	import * as Sidebar from '$lib/components/ui/sidebar';
	import ChevronRight from '@lucide/svelte/icons/chevron-right';
	import { page } from '$app/state';
	import { t } from '$lib/i18n.svelte';

	/** Highlight the section matching the current route (dashboard home = exact only). */
	function isRouteActive(url: string, exact = false): boolean {
		const path = page.url.pathname;
		const target = url.endsWith('/') && url.length > 1 ? url.slice(0, -1) : url;
		const current = path.endsWith('/') && path.length > 1 ? path.slice(0, -1) : path;
		if (url.endsWith('/dashboard')) return current === target;
		return exact ? current === target : current === target || current.startsWith(`${target}/`);
	}

	let {
		items
	}: {
		items: {
			titleKey: string;
			url: string;
			// This should be `Component` after @lucide/svelte updates types
			// eslint-disable-next-line @typescript-eslint/no-explicit-any
			icon: any;
			isActive?: boolean;
			items?: {
				titleKey: string;
				url: string;
			}[];
		}[];
	} = $props();
</script>

<Sidebar.Group class="gap-1.5 px-2 py-1.5">
	<Sidebar.GroupLabel>{t('nav.library')}</Sidebar.GroupLabel>
	<Sidebar.Menu class="gap-2">
		{#each items as mainItem (mainItem.titleKey)}
			<Collapsible.Root open={mainItem.isActive}>
				{#snippet child({ props })}
					<Sidebar.MenuItem {...props}>
						<Sidebar.MenuButton isActive={isRouteActive(mainItem.url)}>
							{#snippet tooltipContent()}
								{t(mainItem.titleKey)}
							{/snippet}
							{#snippet child({ props })}
								<!-- eslint-disable svelte/no-navigation-without-resolve -->
								<a href={mainItem.url} {...props}>
									<mainItem.icon />
									<span>{t(mainItem.titleKey)}</span>
								</a>
								<!-- eslint-enable svelte/no-navigation-without-resolve -->
							{/snippet}
						</Sidebar.MenuButton>
						{#if mainItem.items?.length}
							<Collapsible.Trigger>
								{#snippet child({ props })}
									<Sidebar.MenuAction {...props} class="data-[state=open]:rotate-90">
										<ChevronRight class="rtl:-scale-x-100" />
										<span class="sr-only">{t('nav.toggle')}</span>
									</Sidebar.MenuAction>
								{/snippet}
							</Collapsible.Trigger>
							<Collapsible.Content>
								<Sidebar.MenuSub class="gap-1.5 py-1">
									{#each mainItem.items as subItem (subItem.titleKey)}
										<Sidebar.MenuSubItem>
											<Sidebar.MenuSubButton
												href={subItem.url}
												isActive={isRouteActive(subItem.url, subItem.url === mainItem.url)}
											>
												<span>{t(subItem.titleKey)}</span>
											</Sidebar.MenuSubButton>
										</Sidebar.MenuSubItem>
									{/each}
								</Sidebar.MenuSub>
							</Collapsible.Content>
						{/if}
					</Sidebar.MenuItem>
				{/snippet}
			</Collapsible.Root>
		{/each}
	</Sidebar.Menu>
</Sidebar.Group>
