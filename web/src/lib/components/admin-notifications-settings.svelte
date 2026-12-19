<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { LoaderCircle } from 'lucide-svelte';
	import client from '$lib/api';
	import * as Card from '$lib/components/ui/card/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { Switch } from '$lib/components/ui/switch/index.js';
	import { t } from '$lib/i18n.svelte';

	type TestMessage = { ok: boolean; text: string } | null;

	let loading = $state(true);

	// SMTP
	let smtpHost = $state('');
	let smtpPort = $state(587);
	let smtpUser = $state('');
	let smtpPassword = $state('');
	let smtpPasswordSet = $state(false);
	let smtpFrom = $state('');
	let smtpTls = $state(false);
	let smtpSaving = $state(false);
	let smtpTesting = $state(false);
	let smtpTest: TestMessage = $state(null);

	// Email recipients
	let emailEnabled = $state(false);
	let emailList = $state('');
	let emailSaving = $state(false);

	// Gotify
	let gotifyEnabled = $state(false);
	let gotifyUrl = $state('');
	let gotifyKey = $state('');
	let gotifyKeySet = $state(false);
	let gotifySaving = $state(false);
	let gotifyTesting = $state(false);
	let gotifyTest: TestMessage = $state(null);

	// Ntfy
	let ntfyEnabled = $state(false);
	let ntfyUrl = $state('');
	let ntfySaving = $state(false);
	let ntfyTesting = $state(false);
	let ntfyTest: TestMessage = $state(null);

	// Pushover
	let pushEnabled = $state(false);
	let pushKey = $state('');
	let pushKeySet = $state(false);
	let pushUser = $state('');
	let pushUserSet = $state(false);
	let pushSaving = $state(false);
	let pushTesting = $state(false);
	let pushTest: TestMessage = $state(null);

	const splitList = (value: string) =>
		value
			.split(/[,\n]/)
			.map((s) => s.trim())
			.filter(Boolean);

	async function load() {
		const { data, error } = await client.GET('/api/v1/admin/config/integrations');
		if (error || !data) {
			toast.error(t('notif.loadFailed'));
			loading = false;
			return;
		}
		const n = data.notifications;
		smtpHost = n.smtp_config.smtp_host;
		smtpPort = n.smtp_config.smtp_port;
		smtpUser = n.smtp_config.smtp_user;
		smtpPasswordSet = n.smtp_config.smtp_password_set;
		smtpFrom = n.smtp_config.from_email;
		smtpTls = n.smtp_config.use_tls;
		emailEnabled = n.email_notifications.enabled;
		emailList = n.email_notifications.emails.join(', ');
		gotifyEnabled = n.gotify.enabled;
		gotifyUrl = n.gotify.url;
		gotifyKeySet = n.gotify.api_key_set;
		ntfyEnabled = n.ntfy.enabled;
		ntfyUrl = n.ntfy.url;
		pushEnabled = n.pushover.enabled;
		pushKeySet = n.pushover.api_key_set;
		pushUserSet = n.pushover.user_set;
		loading = false;
	}

	const smtpBody = () => ({
		smtp_host: smtpHost,
		smtp_port: Number(smtpPort),
		smtp_user: smtpUser,
		smtp_password: smtpPassword || undefined,
		from_email: smtpFrom,
		use_tls: smtpTls
	});
	const gotifyBody = () => ({
		enabled: gotifyEnabled,
		url: gotifyUrl,
		api_key: gotifyKey || undefined
	});
	const ntfyBody = () => ({ enabled: ntfyEnabled, url: ntfyUrl });
	const pushoverBody = () => ({
		enabled: pushEnabled,
		api_key: pushKey || undefined,
		user: pushUser || undefined
	});

	async function run<T extends { ok: boolean; message: string }>(
		call: () => Promise<{ data?: T; error?: unknown }>,
		set: (m: TestMessage) => void,
		setBusy: (b: boolean) => void
	) {
		setBusy(true);
		set(null);
		const { data, error } = await call();
		setBusy(false);
		set(
			error || !data
				? { ok: false, text: t('admin.requestFailed') }
				: { ok: data.ok, text: data.message }
		);
	}

	async function saveSmtp() {
		smtpSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/notifications/smtp', {
			body: smtpBody()
		});
		smtpSaving = false;
		if (error || !data) return toast.error(t('notif.smtpSaveFailed'));
		smtpPassword = '';
		smtpPasswordSet = data.notifications.smtp_config.smtp_password_set;
		toast.success(t('notif.smtpSaved'));
	}

	async function saveEmail() {
		emailSaving = true;
		const { error } = await client.PUT('/api/v1/admin/config/notifications/email', {
			body: { enabled: emailEnabled, emails: splitList(emailList) }
		});
		emailSaving = false;
		if (error) return toast.error(t('notif.emailSaveFailed'));
		toast.success(t('notif.emailSaved'));
	}

	async function saveGotify() {
		gotifySaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/notifications/gotify', {
			body: gotifyBody()
		});
		gotifySaving = false;
		if (error || !data) return toast.error(t('notif.gotifySaveFailed'));
		gotifyKey = '';
		gotifyKeySet = data.notifications.gotify.api_key_set;
		toast.success(t('notif.gotifySaved'));
	}

	async function saveNtfy() {
		ntfySaving = true;
		const { error } = await client.PUT('/api/v1/admin/config/notifications/ntfy', {
			body: ntfyBody()
		});
		ntfySaving = false;
		if (error) return toast.error(t('notif.ntfySaveFailed'));
		toast.success(t('notif.ntfySaved'));
	}

	async function savePushover() {
		pushSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/notifications/pushover', {
			body: pushoverBody()
		});
		pushSaving = false;
		if (error || !data) return toast.error(t('notif.pushoverSaveFailed'));
		pushKey = '';
		pushUser = '';
		pushKeySet = data.notifications.pushover.api_key_set;
		pushUserSet = data.notifications.pushover.user_set;
		toast.success(t('notif.pushoverSaved'));
	}

	onMount(load);
</script>

<Card.Root id="notifications-smtp">
	<Card.Header>
		<Card.Title>{t('notif.smtpTitle')}</Card.Title>
		<Card.Description>
			{t('notif.smtpDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="smtp-host">{t('notif.smtpHost')}</Label>
				<Input
					bind:value={smtpHost}
					id="smtp-host"
					placeholder="smtp.example.com"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="smtp-port">{t('notif.smtpPort')}</Label>
				<Input
					bind:value={smtpPort}
					id="smtp-port"
					type="number"
					min="1"
					max="65535"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="smtp-user">{t('notif.smtpUser')}</Label>
				<Input bind:value={smtpUser} id="smtp-user" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="smtp-password">{t('notif.smtpPass')}</Label>
				<Input
					bind:value={smtpPassword}
					id="smtp-password"
					type="password"
					autocomplete="new-password"
					placeholder={smtpPasswordSet ? t('admin.keepCurrent') : t('auth.password')}
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="smtp-from">{t('notif.from')}</Label>
				<Input
					bind:value={smtpFrom}
					id="smtp-from"
					placeholder="mediamanager@example.com"
					disabled={loading}
				/>
			</div>
			<div class="flex items-end gap-3 pb-2">
				<Switch bind:checked={smtpTls} id="smtp-tls" disabled={loading} />
				<Label for="smtp-tls">{t('notif.tls')}</Label>
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveSmtp} disabled={loading || smtpSaving}>
				{#if smtpSaving}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.saveSmtp')}
			</Button>
			<Button
				variant="outline"
				disabled={loading || smtpTesting}
				onclick={() =>
					run(
						() => client.POST('/api/v1/admin/config/notifications/smtp/test', { body: smtpBody() }),
						(m) => (smtpTest = m),
						(b) => (smtpTesting = b)
					)}
			>
				{#if smtpTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.sendTestEmail')}
			</Button>
			{#if smtpTest}
				<p class="w-full text-sm {smtpTest.ok ? 'text-success' : 'text-destructive'}">
					{smtpTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="notifications-email">
	<Card.Header>
		<Card.Title>{t('notif.recipientsTitle')}</Card.Title>
		<Card.Description>{t('notif.recipientsDesc')}</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={emailEnabled} id="email-enabled" disabled={loading} />
			<Label for="email-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="space-y-1.5">
			<Label for="email-list">{t('notif.recipientsLabel')}</Label>
			<Input
				bind:value={emailList}
				id="email-list"
				placeholder="admin@example.com"
				disabled={loading}
			/>
		</div>
		<Button onclick={saveEmail} disabled={loading || emailSaving}>
			{#if emailSaving}<LoaderCircle class="animate-spin" />{/if}
			{t('notif.saveRecipients')}
		</Button>
	</Card.Content>
</Card.Root>

<Card.Root id="notifications-gotify">
	<Card.Header>
		<Card.Title>{t('notif.gotifyTitle')}</Card.Title>
		<Card.Description>{t('notif.gotifyDesc')}</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={gotifyEnabled} id="gotify-enabled" disabled={loading} />
			<Label for="gotify-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="gotify-url">{t('notif.serverUrl')}</Label>
				<Input
					bind:value={gotifyUrl}
					id="gotify-url"
					placeholder="https://gotify.example.com"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="gotify-key">{t('notif.apiKeyApp')}</Label>
				<Input
					bind:value={gotifyKey}
					id="gotify-key"
					type="password"
					autocomplete="new-password"
					placeholder={gotifyKeySet ? t('admin.keepCurrent') : t('admin.apiKey')}
					disabled={loading}
				/>
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveGotify} disabled={loading || gotifySaving}>
				{#if gotifySaving}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.saveGotify')}
			</Button>
			<Button
				variant="outline"
				disabled={loading || gotifyTesting}
				onclick={() =>
					run(
						() =>
							client.POST('/api/v1/admin/config/notifications/gotify/test', { body: gotifyBody() }),
						(m) => (gotifyTest = m),
						(b) => (gotifyTesting = b)
					)}
			>
				{#if gotifyTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.sendTest')}
			</Button>
			{#if gotifyTest}
				<p class="w-full text-sm {gotifyTest.ok ? 'text-success' : 'text-destructive'}">
					{gotifyTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="notifications-ntfy">
	<Card.Header>
		<Card.Title>{t('notif.ntfyTitle')}</Card.Title>
		<Card.Description>{t('notif.ntfyDesc')}</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={ntfyEnabled} id="ntfy-enabled" disabled={loading} />
			<Label for="ntfy-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="space-y-1.5">
			<Label for="ntfy-url">{t('notif.topicUrl')}</Label>
			<Input
				bind:value={ntfyUrl}
				id="ntfy-url"
				placeholder="https://ntfy.sh/your-topic"
				disabled={loading}
			/>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveNtfy} disabled={loading || ntfySaving}>
				{#if ntfySaving}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.saveNtfy')}
			</Button>
			<Button
				variant="outline"
				disabled={loading || ntfyTesting}
				onclick={() =>
					run(
						() => client.POST('/api/v1/admin/config/notifications/ntfy/test', { body: ntfyBody() }),
						(m) => (ntfyTest = m),
						(b) => (ntfyTesting = b)
					)}
			>
				{#if ntfyTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.sendTest')}
			</Button>
			{#if ntfyTest}
				<p class="w-full text-sm {ntfyTest.ok ? 'text-success' : 'text-destructive'}">
					{ntfyTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="notifications-pushover">
	<Card.Header>
		<Card.Title>{t('notif.pushoverTitle')}</Card.Title>
		<Card.Description>{t('notif.pushoverDesc')}</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={pushEnabled} id="push-enabled" disabled={loading} />
			<Label for="push-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="push-key">{t('admin.apiKey')}</Label>
				<Input
					bind:value={pushKey}
					id="push-key"
					type="password"
					autocomplete="new-password"
					placeholder={pushKeySet ? t('admin.keepCurrent') : t('admin.apiKey')}
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="push-user">{t('notif.userKey')}</Label>
				<Input
					bind:value={pushUser}
					id="push-user"
					type="password"
					autocomplete="new-password"
					placeholder={pushUserSet ? t('admin.keepCurrent') : t('notif.userKey')}
					disabled={loading}
				/>
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={savePushover} disabled={loading || pushSaving}>
				{#if pushSaving}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.savePushover')}
			</Button>
			<Button
				variant="outline"
				disabled={loading || pushTesting}
				onclick={() =>
					run(
						() =>
							client.POST('/api/v1/admin/config/notifications/pushover/test', {
								body: pushoverBody()
							}),
						(m) => (pushTest = m),
						(b) => (pushTesting = b)
					)}
			>
				{#if pushTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('notif.sendTest')}
			</Button>
			{#if pushTest}
				<p class="w-full text-sm {pushTest.ok ? 'text-success' : 'text-destructive'}">
					{pushTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>
