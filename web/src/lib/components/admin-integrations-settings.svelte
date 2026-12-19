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
	let qbSaving = $state(false);
	let jbSaving = $state(false);
	let qbTesting = $state(false);
	let jbTesting = $state(false);
	let qbTest: TestMessage = $state(null);
	let jbTest: TestMessage = $state(null);

	let qbEnabled = $state(false);
	let qbHost = $state('http://localhost');
	let qbPort = $state(8080);
	let qbUsername = $state('admin');
	let qbPassword = $state('');
	let qbPasswordSet = $state(false);
	let qbCategoryName = $state('MediaManager');
	let qbCategorySavePath = $state('/data/torrents');

	let pwEnabled = $state(false);
	let pwUrl = $state('http://localhost:9696');
	let pwApiKey = $state('');
	let pwApiKeySet = $state(false);
	let pwTimeout = $state(60);
	let pwSaving = $state(false);
	let pwTesting = $state(false);
	let pwTest: TestMessage = $state(null);

	let trEnabled = $state(false);
	let trHost = $state('localhost');
	let trPort = $state(9091);
	let trUsername = $state('');
	let trPassword = $state('');
	let trPasswordSet = $state(false);
	let trHttps = $state(true);
	let trPath = $state('/transmission/rpc');
	let trSaving = $state(false);
	let trTesting = $state(false);
	let trTest: TestMessage = $state(null);

	let sabEnabled = $state(false);
	let sabHost = $state('http://localhost');
	let sabPort = $state(8080);
	let sabApiKey = $state('');
	let sabApiKeySet = $state(false);
	let sabBasePath = $state('/api');
	let sabSaving = $state(false);
	let sabTesting = $state(false);
	let sabTest: TestMessage = $state(null);

	let jbEnabled = $state(false);
	let jbUrl = $state('http://localhost:9117');
	let jbApiKey = $state('');
	let jbApiKeySet = $state(false);
	let jbIndexers = $state('all');
	let jbTimeout = $state(60);

	function qbBody() {
		return {
			enabled: qbEnabled,
			host: qbHost,
			port: Number(qbPort),
			username: qbUsername,
			password: qbPassword || undefined,
			category_name: qbCategoryName,
			category_save_path: qbCategorySavePath
		};
	}

	function jbBody() {
		return {
			enabled: jbEnabled,
			url: jbUrl,
			api_key: jbApiKey || undefined,
			indexers: jbIndexers
				.split(/[,\n]/)
				.map((s) => s.trim())
				.filter(Boolean),
			timeout_seconds: Number(jbTimeout)
		};
	}

	function pwBody() {
		return {
			enabled: pwEnabled,
			url: pwUrl,
			api_key: pwApiKey || undefined,
			timeout_seconds: Number(pwTimeout)
		};
	}

	function trBody() {
		return {
			enabled: trEnabled,
			host: trHost,
			port: Number(trPort),
			username: trUsername,
			password: trPassword || undefined,
			https_enabled: trHttps,
			path: trPath
		};
	}

	function sabBody() {
		return {
			enabled: sabEnabled,
			host: sabHost,
			port: Number(sabPort),
			api_key: sabApiKey || undefined,
			base_path: sabBasePath
		};
	}

	async function load() {
		const { data, error } = await client.GET('/api/v1/admin/config/integrations');
		if (error || !data) {
			toast.error(t('integrations.loadFailed'));
			loading = false;
			return;
		}
		qbEnabled = data.qbittorrent.enabled;
		qbHost = data.qbittorrent.host;
		qbPort = data.qbittorrent.port;
		qbUsername = data.qbittorrent.username;
		qbPasswordSet = data.qbittorrent.password_set;
		qbCategoryName = data.qbittorrent.category_name;
		qbCategorySavePath = data.qbittorrent.category_save_path;
		pwEnabled = data.prowlarr.enabled;
		pwUrl = data.prowlarr.url;
		pwApiKeySet = data.prowlarr.api_key_set;
		pwTimeout = data.prowlarr.timeout_seconds;
		trEnabled = data.transmission.enabled;
		trHost = data.transmission.host;
		trPort = data.transmission.port;
		trUsername = data.transmission.username;
		trPasswordSet = data.transmission.password_set;
		trHttps = data.transmission.https_enabled;
		trPath = data.transmission.path;
		sabEnabled = data.sabnzbd.enabled;
		sabHost = data.sabnzbd.host;
		sabPort = data.sabnzbd.port;
		sabApiKeySet = data.sabnzbd.api_key_set;
		sabBasePath = data.sabnzbd.base_path;
		jbEnabled = data.jackett.enabled;
		jbUrl = data.jackett.url;
		jbApiKeySet = data.jackett.api_key_set;
		jbIndexers = data.jackett.indexers.join(', ');
		jbTimeout = data.jackett.timeout_seconds;
		loading = false;
	}

	async function saveQbittorrent() {
		qbSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/qbittorrent', {
			body: qbBody()
		});
		qbSaving = false;
		if (error || !data) {
			toast.error(t('integrations.qbSaveFailed'));
			return;
		}
		qbPassword = '';
		qbPasswordSet = data.qbittorrent.password_set;
		toast.success(t('integrations.qbSaved'));
	}

	async function saveJackett() {
		jbSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/jackett', {
			body: jbBody()
		});
		jbSaving = false;
		if (error || !data) {
			toast.error(t('integrations.jbSaveFailed'));
			return;
		}
		jbApiKey = '';
		jbApiKeySet = data.jackett.api_key_set;
		toast.success(t('integrations.jbSaved'));
	}

	async function testQbittorrent() {
		qbTesting = true;
		qbTest = null;
		const { data, error } = await client.POST('/api/v1/admin/config/qbittorrent/test', {
			body: qbBody()
		});
		qbTesting = false;
		qbTest = error
			? { ok: false, text: t('admin.requestFailed') }
			: { ok: data.ok, text: data.message };
	}

	async function testJackett() {
		jbTesting = true;
		jbTest = null;
		const { data, error } = await client.POST('/api/v1/admin/config/jackett/test', {
			body: jbBody()
		});
		jbTesting = false;
		jbTest = error
			? { ok: false, text: t('admin.requestFailed') }
			: { ok: data.ok, text: data.message };
	}

	async function saveProwlarr() {
		pwSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/prowlarr', {
			body: pwBody()
		});
		pwSaving = false;
		if (error || !data) {
			toast.error(t('integrations.pwSaveFailed'));
			return;
		}
		pwApiKey = '';
		pwApiKeySet = data.prowlarr.api_key_set;
		toast.success(t('integrations.pwSaved'));
	}

	async function testProwlarr() {
		pwTesting = true;
		pwTest = null;
		const { data, error } = await client.POST('/api/v1/admin/config/prowlarr/test', {
			body: pwBody()
		});
		pwTesting = false;
		pwTest = error
			? { ok: false, text: t('admin.requestFailed') }
			: { ok: data.ok, text: data.message };
	}

	async function saveTransmission() {
		trSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/transmission', {
			body: trBody()
		});
		trSaving = false;
		if (error || !data) {
			toast.error(t('integrations.trSaveFailed'));
			return;
		}
		trPassword = '';
		trPasswordSet = data.transmission.password_set;
		toast.success(t('integrations.trSaved'));
	}

	async function testTransmission() {
		trTesting = true;
		trTest = null;
		const { data, error } = await client.POST('/api/v1/admin/config/transmission/test', {
			body: trBody()
		});
		trTesting = false;
		trTest = error
			? { ok: false, text: t('admin.requestFailed') }
			: { ok: data.ok, text: data.message };
	}

	async function saveSabnzbd() {
		sabSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/sabnzbd', {
			body: sabBody()
		});
		sabSaving = false;
		if (error || !data) {
			toast.error(t('integrations.sabSaveFailed'));
			return;
		}
		sabApiKey = '';
		sabApiKeySet = data.sabnzbd.api_key_set;
		toast.success(t('integrations.sabSaved'));
	}

	async function testSabnzbd() {
		sabTesting = true;
		sabTest = null;
		const { data, error } = await client.POST('/api/v1/admin/config/sabnzbd/test', {
			body: sabBody()
		});
		sabTesting = false;
		sabTest = error
			? { ok: false, text: t('admin.requestFailed') }
			: { ok: data.ok, text: data.message };
	}

	onMount(load);
</script>

<Card.Root id="qbittorrent">
	<Card.Header>
		<Card.Title>qBittorrent</Card.Title>
		<Card.Description>
			{t('integrations.qbDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={qbEnabled} id="qb-enabled" disabled={loading} />
			<Label for="qb-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="qb-host">{t('admin.host')}</Label>
				<Input bind:value={qbHost} id="qb-host" placeholder="http://localhost" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="qb-port">{t('admin.port')}</Label>
				<Input
					bind:value={qbPort}
					id="qb-port"
					type="number"
					min="1"
					max="65535"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="qb-username">{t('admin.username')}</Label>
				<Input bind:value={qbUsername} id="qb-username" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="qb-password">{t('admin.password')}</Label>
				<Input
					bind:value={qbPassword}
					id="qb-password"
					type="password"
					autocomplete="new-password"
					placeholder={qbPasswordSet ? t('admin.keepCurrent') : t('auth.password')}
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="qb-category">{t('integrations.qbCategoryName')}</Label>
				<Input bind:value={qbCategoryName} id="qb-category" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="qb-save-path">{t('integrations.qbCategoryPath')}</Label>
				<Input bind:value={qbCategorySavePath} id="qb-save-path" disabled={loading} />
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveQbittorrent} disabled={loading || qbSaving}>
				{#if qbSaving}<LoaderCircle class="animate-spin" />{/if}
				{t('integrations.saveQb')}
			</Button>
			<Button variant="outline" onclick={testQbittorrent} disabled={loading || qbTesting}>
				{#if qbTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('admin.testConnection')}
			</Button>
			{#if qbTest}
				<p class="w-full text-sm {qbTest.ok ? 'text-success' : 'text-destructive'}">
					{qbTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="jackett">
	<Card.Header>
		<Card.Title>Jackett</Card.Title>
		<Card.Description>
			{t('integrations.jbDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={jbEnabled} id="jb-enabled" disabled={loading} />
			<Label for="jb-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="jb-url">{t('admin.url')}</Label>
				<Input
					bind:value={jbUrl}
					id="jb-url"
					placeholder="http://localhost:9117"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="jb-timeout">{t('admin.timeout')}</Label>
				<Input
					bind:value={jbTimeout}
					id="jb-timeout"
					type="number"
					min="1"
					max="600"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5 sm:col-span-2">
				<Label for="jb-api-key">{t('admin.apiKey')}</Label>
				<Input
					bind:value={jbApiKey}
					id="jb-api-key"
					type="password"
					autocomplete="new-password"
					placeholder={jbApiKeySet ? t('admin.keepCurrent') : t('admin.apiKey')}
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5 sm:col-span-2">
				<Label for="jb-indexers">{t('integrations.jbIndexers')}</Label>
				<Input bind:value={jbIndexers} id="jb-indexers" placeholder="all" disabled={loading} />
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveJackett} disabled={loading || jbSaving}>
				{#if jbSaving}<LoaderCircle class="animate-spin" />{/if}
				{t('integrations.saveJackett')}
			</Button>
			<Button variant="outline" onclick={testJackett} disabled={loading || jbTesting}>
				{#if jbTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('admin.testConnection')}
			</Button>
			{#if jbTest}
				<p class="w-full text-sm {jbTest.ok ? 'text-success' : 'text-destructive'}">
					{jbTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="prowlarr">
	<Card.Header>
		<Card.Title>Prowlarr</Card.Title>
		<Card.Description>
			{t('integrations.pwDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={pwEnabled} id="pw-enabled" disabled={loading} />
			<Label for="pw-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="pw-url">{t('admin.url')}</Label>
				<Input
					bind:value={pwUrl}
					id="pw-url"
					placeholder="http://localhost:9696"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="pw-timeout">{t('admin.timeout')}</Label>
				<Input
					bind:value={pwTimeout}
					id="pw-timeout"
					type="number"
					min="1"
					max="600"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5 sm:col-span-2">
				<Label for="pw-api-key">{t('admin.apiKey')}</Label>
				<Input
					bind:value={pwApiKey}
					id="pw-api-key"
					type="password"
					autocomplete="new-password"
					placeholder={pwApiKeySet ? t('admin.keepCurrent') : t('admin.apiKey')}
					disabled={loading}
				/>
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveProwlarr} disabled={loading || pwSaving}>
				{#if pwSaving}<LoaderCircle class="animate-spin" />{/if}
				{t('integrations.saveProwlarr')}
			</Button>
			<Button variant="outline" onclick={testProwlarr} disabled={loading || pwTesting}>
				{#if pwTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('admin.testConnection')}
			</Button>
			{#if pwTest}
				<p class="w-full text-sm {pwTest.ok ? 'text-success' : 'text-destructive'}">
					{pwTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="transmission">
	<Card.Header>
		<Card.Title>Transmission</Card.Title>
		<Card.Description>
			{t('integrations.trDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex flex-wrap items-center gap-x-6 gap-y-3">
			<div class="flex items-center gap-3">
				<Switch bind:checked={trEnabled} id="tr-enabled" disabled={loading} />
				<Label for="tr-enabled">{t('admin.enabled')}</Label>
			</div>
			<div class="flex items-center gap-3">
				<Switch bind:checked={trHttps} id="tr-https" disabled={loading} />
				<Label for="tr-https">{t('integrations.trUseHttps')}</Label>
			</div>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="tr-host">{t('admin.host')}</Label>
				<Input bind:value={trHost} id="tr-host" placeholder="localhost" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="tr-port">{t('admin.port')}</Label>
				<Input
					bind:value={trPort}
					id="tr-port"
					type="number"
					min="1"
					max="65535"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="tr-username">{t('admin.username')}</Label>
				<Input bind:value={trUsername} id="tr-username" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="tr-password">{t('admin.password')}</Label>
				<Input
					bind:value={trPassword}
					id="tr-password"
					type="password"
					autocomplete="new-password"
					placeholder={trPasswordSet ? t('admin.keepCurrent') : t('auth.password')}
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5 sm:col-span-2">
				<Label for="tr-path">{t('integrations.trRpcPath')}</Label>
				<Input
					bind:value={trPath}
					id="tr-path"
					placeholder="/transmission/rpc"
					disabled={loading}
				/>
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveTransmission} disabled={loading || trSaving}>
				{#if trSaving}<LoaderCircle class="animate-spin" />{/if}
				{t('integrations.saveTransmission')}
			</Button>
			<Button variant="outline" onclick={testTransmission} disabled={loading || trTesting}>
				{#if trTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('admin.testConnection')}
			</Button>
			{#if trTest}
				<p class="w-full text-sm {trTest.ok ? 'text-success' : 'text-destructive'}">
					{trTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>

<Card.Root id="sabnzbd">
	<Card.Header>
		<Card.Title>SABnzbd</Card.Title>
		<Card.Description>
			{t('integrations.sabDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex items-center gap-3">
			<Switch bind:checked={sabEnabled} id="sab-enabled" disabled={loading} />
			<Label for="sab-enabled">{t('admin.enabled')}</Label>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="sab-host">{t('admin.host')}</Label>
				<Input
					bind:value={sabHost}
					id="sab-host"
					placeholder="http://localhost"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="sab-port">{t('admin.port')}</Label>
				<Input
					bind:value={sabPort}
					id="sab-port"
					type="number"
					min="1"
					max="65535"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="sab-base-path">{t('integrations.sabBasePath')}</Label>
				<Input bind:value={sabBasePath} id="sab-base-path" placeholder="/api" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="sab-api-key">{t('admin.apiKey')}</Label>
				<Input
					bind:value={sabApiKey}
					id="sab-api-key"
					type="password"
					autocomplete="new-password"
					placeholder={sabApiKeySet ? t('admin.keepCurrent') : t('admin.apiKey')}
					disabled={loading}
				/>
			</div>
		</div>
		<div class="flex flex-wrap items-center gap-2">
			<Button onclick={saveSabnzbd} disabled={loading || sabSaving}>
				{#if sabSaving}<LoaderCircle class="animate-spin" />{/if}
				{t('integrations.saveSabnzbd')}
			</Button>
			<Button variant="outline" onclick={testSabnzbd} disabled={loading || sabTesting}>
				{#if sabTesting}<LoaderCircle class="animate-spin" />{/if}
				{t('admin.testConnection')}
			</Button>
			{#if sabTest}
				<p class="w-full text-sm {sabTest.ok ? 'text-success' : 'text-destructive'}">
					{sabTest.text}
				</p>
			{/if}
		</div>
	</Card.Content>
</Card.Root>
