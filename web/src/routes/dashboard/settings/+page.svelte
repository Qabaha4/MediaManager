<script lang="ts">
	import PageHeading from '$lib/components/page-heading.svelte';
	import PageHeader from '$lib/components/page-header.svelte';
	import UserTable from '$lib/components/user-data-table.svelte';
	import { page } from '$app/state';
	import * as Card from '$lib/components/ui/card/index.js';
	import * as Tabs from '$lib/components/ui/tabs/index.js';
	import { getContext } from 'svelte';
	import UserSettings from '$lib/components/user-settings.svelte';
	import PasskeySettings from '$lib/components/passkey-settings.svelte';
	import AdminIntegrationsSettings from '$lib/components/admin-integrations-settings.svelte';
	import AdminAppearanceSettings from '$lib/components/admin-appearance-settings.svelte';
	import AdminNotificationsSettings from '$lib/components/admin-notifications-settings.svelte';
	import AdminScoringRulesSettings from '$lib/components/admin-scoring-rules-settings.svelte';
	import AdminLibrariesAuthSettings from '$lib/components/admin-libraries-auth-settings.svelte';
	import AdminSystemSettings from '$lib/components/admin-system-settings.svelte';
	import { resolve } from '$app/paths';
	import type { UserRead } from '$lib/api/api';
	import { t } from '$lib/i18n.svelte';
	import LanguageSwitcher from '$lib/components/language-switcher.svelte';

	let currentUser: () => UserRead = getContext('user');
	let users: UserRead[] = $derived(
		page.data.users.filter((user: UserRead) => user.id !== currentUser().id)
	);
	let tab = $state('users');
</script>

<svelte:head>
	<title>{t('settings.pageTitle')}</title>
	<meta content="Manage your MediaManager settings and user preferences" name="description" />
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('settings.title') }
	]}
/>

<main class="page-shell">
	<PageHeading title={t('settings.title')} subtitle={t('settings.subtitle')} />
	<Card.Root id="language">
		<Card.Header>
			<Card.Title>{t('settings.language')}</Card.Title>
			<Card.Description>{t('settings.languageDesc')}</Card.Description>
		</Card.Header>
		<Card.Content class="space-y-3">
			<LanguageSwitcher />
			<p class="text-xs text-muted-foreground">{t('settings.mediaLanguageNote')}</p>
		</Card.Content>
	</Card.Root>
	<Card.Root id="me">
		<Card.Header>
			<Card.Title>{t('settings.you')}</Card.Title>
			<Card.Description>{t('settings.youDesc')}</Card.Description>
		</Card.Header>
		<Card.Content>
			<UserSettings />
		</Card.Content>
	</Card.Root>
	<PasskeySettings />
	{#if currentUser().is_superuser}
		<Tabs.Root bind:value={tab} class="w-full">
			<Tabs.List class="h-auto w-full max-w-full justify-start overflow-x-auto">
				<Tabs.Trigger value="users" class="shrink-0">{t('settings.tabUsers')}</Tabs.Trigger>
				<Tabs.Trigger value="appearance" class="shrink-0"
					>{t('settings.tabAppearance')}</Tabs.Trigger
				>
				<Tabs.Trigger value="integrations" class="shrink-0"
					>{t('settings.tabIntegrations')}</Tabs.Trigger
				>
				<Tabs.Trigger value="notifications" class="shrink-0"
					>{t('settings.tabNotifications')}</Tabs.Trigger
				>
				<Tabs.Trigger value="scoring" class="shrink-0">{t('settings.tabScoring')}</Tabs.Trigger>
				<Tabs.Trigger value="libraries" class="shrink-0">{t('settings.tabLibraries')}</Tabs.Trigger>
				<Tabs.Trigger value="system" class="shrink-0">{t('settings.tabSystem')}</Tabs.Trigger>
			</Tabs.List>
			<Tabs.Content value="users" class="space-y-4 pt-4">
				<Card.Root id="users">
					<Card.Header>
						<Card.Title>{t('settings.users')}</Card.Title>
						<Card.Description>{t('settings.usersDesc')}</Card.Description>
					</Card.Header>
					<Card.Content>
						<UserTable {users} />
					</Card.Content>
				</Card.Root>
			</Tabs.Content>
			<Tabs.Content value="appearance" class="space-y-4 pt-4">
				<AdminAppearanceSettings />
			</Tabs.Content>
			<Tabs.Content value="integrations" class="space-y-4 pt-4">
				<AdminIntegrationsSettings />
			</Tabs.Content>
			<Tabs.Content value="notifications" class="space-y-4 pt-4">
				<AdminNotificationsSettings />
			</Tabs.Content>
			<Tabs.Content value="scoring" class="pt-4">
				<AdminScoringRulesSettings />
			</Tabs.Content>
			<Tabs.Content value="libraries" class="space-y-4 pt-4">
				<AdminLibrariesAuthSettings />
			</Tabs.Content>
			<Tabs.Content value="system" class="space-y-4 pt-4">
				<AdminSystemSettings />
			</Tabs.Content>
		</Tabs.Root>
	{/if}
</main>
