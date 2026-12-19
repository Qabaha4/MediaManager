<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { Bell, BellOff, LoaderCircle } from 'lucide-svelte';
	import { Button } from '$lib/components/ui/button/index.js';
	import client from '$lib/api';
	import { base64UrlToBytes } from '$lib/passkey';
	import { t } from '$lib/i18n.svelte';

	const supported =
		typeof window !== 'undefined' &&
		'serviceWorker' in navigator &&
		'PushManager' in window &&
		'Notification' in window;

	let configured = $state(false);
	let subscribed = $state(false);
	let busy = $state(false);
	let checked = $state(false);

	async function refresh() {
		if (!supported) return;
		const { data, error } = await client.GET('/api/v1/push/config');
		if (error || !data?.configured || !data.public_key) {
			checked = true;
			return;
		}
		configured = true;
		try {
			const registration = await navigator.serviceWorker.ready;
			subscribed = !!(await registration.pushManager.getSubscription());
		} catch {
			subscribed = false;
		}
		checked = true;
	}

	async function toggle() {
		busy = true;
		try {
			const registration = await navigator.serviceWorker.ready;
			if (subscribed) {
				const sub = await registration.pushManager.getSubscription();
				if (sub) {
					await client.POST('/api/v1/push/unsubscribe', {
						body: { endpoint: sub.endpoint }
					});
					await sub.unsubscribe();
				}
				subscribed = false;
				toast.success(t('push.disabled'));
				return;
			}

			const permission = await Notification.requestPermission();
			if (permission !== 'granted') {
				toast.error(t('push.permissionDenied'));
				return;
			}
			const { data } = await client.GET('/api/v1/push/config');
			if (!data?.public_key) throw new Error('Push not configured on server');
			const sub = await registration.pushManager.subscribe({
				userVisibleOnly: true,
				applicationServerKey: base64UrlToBytes(data.public_key) as BufferSource
			});
			const { error } = await client.POST('/api/v1/push/subscribe', {
				body: { subscription: sub.toJSON() as never }
			});
			if (error) throw new Error('subscribe failed');
			subscribed = true;
			toast.success(t('push.enabled'));
		} catch {
			toast.error(t('push.failed'));
		}
		busy = false;
	}

	onMount(refresh);
</script>

{#if supported && configured}
	<Button variant="outline" onclick={toggle} disabled={busy || !checked}>
		{#if busy}
			<LoaderCircle class="animate-spin" />
		{:else if subscribed}
			<BellOff />
		{:else}
			<Bell />
		{/if}
		{subscribed ? t('push.disable') : t('push.enable')}
	</Button>
{/if}
