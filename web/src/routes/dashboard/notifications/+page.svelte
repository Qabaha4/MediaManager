<script lang="ts">
	import PageHeading from '$lib/components/page-heading.svelte';
	import PushSubscribe from '$lib/components/push-subscribe.svelte';
	import PageHeader from '$lib/components/page-header.svelte';
	import { onMount } from 'svelte';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Check, ChevronRight, Mail } from 'lucide-svelte';
	import ActionIconButton from '$lib/components/action-icon-button.svelte';
	import { t } from '$lib/i18n.svelte';

	import client from '$lib/api';
	import type { Notification } from '$lib/api/api';
	import { resolve } from '$app/paths';

	let unreadNotifications: Notification[] = [];
	let readNotifications: Notification[] = [];
	let loading = true;
	let showRead = false;
	let markingAllAsRead = false;

	async function fetchNotifications() {
		loading = true;
		const unread = await client.GET('/api/v1/notification/unread');
		const all = await client.GET('/api/v1/notification');
		unreadNotifications = unread.data!;
		readNotifications = all.data!.filter((n) => n.read);
		loading = false;
	}

	async function markAsRead(notificationId: string) {
		const { response } = await client.PATCH('/api/v1/notification/{notification_id}/read', {
			params: { path: { notification_id: notificationId } }
		});

		if (response.ok) {
			const notification = unreadNotifications.find((n) => n.id === notificationId);
			if (notification) {
				notification.read = true;
				readNotifications = [notification, ...readNotifications];
				unreadNotifications = unreadNotifications.filter((n) => n.id !== notificationId);
			}
		}
	}

	async function markAsUnread(notificationId: string) {
		const { response } = await client.PATCH('/api/v1/notification/{notification_id}/unread', {
			params: { path: { notification_id: notificationId } }
		});

		if (response.ok) {
			const notification = readNotifications.find((n) => n.id === notificationId);
			if (notification) {
				notification.read = false;
				unreadNotifications = [notification, ...unreadNotifications];
				readNotifications = readNotifications.filter((n) => n.id !== notificationId);
			}
		}
	}

	async function markAllAsRead() {
		if (unreadNotifications.length === 0) return;

		try {
			markingAllAsRead = true;
			const promises = unreadNotifications.map((notification) =>
				client.PATCH('/api/v1/notification/{notification_id}/read', {
					params: { path: { notification_id: notification.id! } }
				})
			);

			await Promise.all(promises);

			// Move all unread to read
			readNotifications = [
				...unreadNotifications.map((n) => ({ ...n, read: true })),
				...readNotifications
			];
			unreadNotifications = [];
		} catch (error) {
			console.error('Failed to mark all notifications as read:', error);
		} finally {
			markingAllAsRead = false;
		}
	}

	onMount(() => {
		fetchNotifications();

		const interval = setInterval(fetchNotifications, 30000);
		return () => clearInterval(interval);
	});
</script>

<svelte:head>
	<title>{t('notifications.pageTitle')}</title>
</svelte:head>

<PageHeader
	crumbs={[
		{ label: t('nav.home'), href: resolve('/dashboard', {}) },
		{ label: t('notifications.title') }
	]}
/>

<main class="page-shell">
	<PageHeading title={t('notifications.title')} subtitle={t('notifications.subtitle')}>
		{#if unreadNotifications.length > 0}
			<Button onclick={() => markAllAsRead()} disabled={markingAllAsRead}>
				{#if markingAllAsRead}
					<div class="size-4 animate-spin rounded-full border-b-2 border-primary-foreground"></div>
				{/if}
				{t('notifications.markAllRead')}
			</Button>
		{/if}
		<PushSubscribe />
	</PageHeading>

	{#if loading}
		<div class="flex items-center justify-center py-12">
			<div class="size-8 animate-spin rounded-full border-b-2 border-brand"></div>
		</div>
	{:else}
		<section class="space-y-3">
			<div class="section-heading">
				<h2>{t('notifications.unread')}</h2>
				<span class="telemetry text-muted-foreground"
					>{t('notifications.pending', { count: unreadNotifications.length })}</span
				>
			</div>
			{#if unreadNotifications.length === 0}
				<div class="rounded-2xl border border-success/20 bg-success/10 p-6 text-center">
					<p class="font-semibold text-success">{t('notifications.allCaughtUp')}</p>
					<p class="mt-1 text-sm text-muted-foreground">{t('notifications.noUnread')}</p>
				</div>
			{:else}
				<div class="space-y-3">
					{#each unreadNotifications as notification (notification.id)}
						<article
							class="flex items-start justify-between gap-4 rounded-2xl border border-brand/35 bg-card p-4 shadow-[0_16px_36px_-26px_oklch(0_0_0/0.55)]"
						>
							<div class="flex min-w-0 flex-1 items-start gap-3">
								<span class="mt-1.5 size-2 shrink-0 rounded-full bg-brand" aria-hidden="true"
								></span>
								<div class="min-w-0">
									<p class="text-sm leading-relaxed font-medium text-foreground">
										{notification.message}
									</p>
									<p class="telemetry mt-1.5 text-muted-foreground">
										{new Date(notification.timestamp ?? 0).toLocaleDateString()}
									</p>
								</div>
							</div>
							<ActionIconButton
								label={t('notifications.markRead')}
								onclick={() => markAsRead(notification.id ?? '')}
								variant="outline"
							>
								<Check class="size-4" />
							</ActionIconButton>
						</article>
					{/each}
				</div>
			{/if}
		</section>

		<div>
			<Button
				variant="ghost"
				size="sm"
				class="gap-1 text-muted-foreground hover:text-foreground"
				onclick={() => (showRead = !showRead)}
				aria-expanded={showRead}
			>
				<ChevronRight class="transition-transform {showRead ? 'rotate-90' : ''}" />
				<span>{t('notifications.readSection', { count: readNotifications.length })}</span>
			</Button>
		</div>

		{#if showRead}
			<section class="space-y-3">
				{#if readNotifications.length === 0}
					<div class="rounded-2xl border border-dashed border-border p-6 text-center">
						<p class="text-sm text-muted-foreground">{t('notifications.noRead')}</p>
					</div>
				{:else}
					<div class="space-y-3">
						{#each readNotifications as notification (notification.id)}
							<article
								class="flex items-start justify-between gap-4 rounded-2xl border border-border/70 bg-card/60 p-4"
							>
								<div class="min-w-0 flex-1">
									<p class="text-sm leading-relaxed text-muted-foreground">
										{notification.message}
									</p>
									<p class="telemetry mt-1.5 text-muted-foreground">
										{new Date(notification.timestamp ?? 0).toLocaleDateString()}
									</p>
								</div>
								<ActionIconButton
									label={t('notifications.markUnread')}
									onclick={() => markAsUnread(notification.id ?? '')}
									variant="outline"
								>
									<Mail class="size-4" />
								</ActionIconButton>
							</article>
						{/each}
					</div>
				{/if}
			</section>
		{/if}
	{/if}
</main>
