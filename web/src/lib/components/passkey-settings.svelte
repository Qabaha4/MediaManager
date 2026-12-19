<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { Fingerprint, LoaderCircle, Trash2 } from 'lucide-svelte';
	import client from '$lib/api';
	import * as Card from '$lib/components/ui/card/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { credentialToJSON, decodeOptions, passkeySupported } from '$lib/passkey';
	import { t } from '$lib/i18n.svelte';

	type PasskeyInfo = {
		id: string;
		name: string;
		created_at?: string | null;
		last_used_at?: string | null;
	};

	let passkeys = $state<PasskeyInfo[]>([]);
	let loading = $state(true);
	let adding = $state(false);
	let deviceName = $state('');

	async function load() {
		const { data, error } = await client.GET('/api/v1/auth/passkey');
		if (!error && data) passkeys = data as PasskeyInfo[];
		loading = false;
	}

	async function addPasskey() {
		if (!passkeySupported) return;
		adding = true;
		try {
			const { data: options, error } = await client.POST('/api/v1/auth/passkey/register/options');
			if (error || !options) throw new Error('Could not start passkey registration');
			const credential = await navigator.credentials.create({
				// eslint-disable-next-line @typescript-eslint/no-explicit-any
				publicKey: decodeOptions(options as Record<string, unknown>) as any
			});
			if (!credential) throw new Error('Passkey creation was cancelled');
			const { error: verifyError } = await client.POST('/api/v1/auth/passkey/register/verify', {
				body: {
					credential: credentialToJSON(credential) as never,
					name: deviceName.trim()
				}
			});
			if (verifyError) throw new Error('Passkey verification failed');
			toast.success(t('passkey.addSuccess'));
			deviceName = '';
			await load();
		} catch (err) {
			const name = err instanceof Error ? err.name : '';
			if (name !== 'NotAllowedError') {
				toast.error(t('passkey.addFailed'));
			}
		}
		adding = false;
	}

	async function deletePasskey(id: string) {
		const { error } = await client.DELETE('/api/v1/auth/passkey/{passkey_id}', {
			params: { path: { passkey_id: id } }
		});
		if (error) return toast.error(t('passkey.deleteFailed'));
		passkeys = passkeys.filter((p) => p.id !== id);
		toast.success(t('passkey.deleted'));
	}

	onMount(load);
</script>

<Card.Root id="passkeys">
	<Card.Header>
		<Card.Title>{t('passkey.title')}</Card.Title>
		<Card.Description>
			{t('passkey.desc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		{#if !passkeySupported}
			<p class="text-sm text-muted-foreground">
				{t('passkey.unsupported')}
			</p>
		{:else}
			{#if loading}
				<p class="text-sm text-muted-foreground">{t('passkey.loading')}</p>
			{:else if passkeys.length === 0}
				<p class="text-sm text-muted-foreground">
					{t('passkey.none')}
				</p>
			{:else}
				<ul class="divide-y">
					{#each passkeys as pk (pk.id)}
						<li class="flex items-center gap-3 py-3">
							<Fingerprint class="size-5 shrink-0 text-muted-foreground" />
							<div class="min-w-0 flex-1">
								<p class="truncate font-medium">{pk.name || t('passkey.defaultName')}</p>
								<p class="text-xs text-muted-foreground">
									{t('passkey.added', {
										date: pk.created_at ? new Date(pk.created_at).toLocaleDateString() : '—'
									})}
									{#if pk.last_used_at}
										· {t('passkey.lastUsed', {
											date: new Date(pk.last_used_at).toLocaleDateString()
										})}
									{/if}
								</p>
							</div>
							<Button
								variant="ghost"
								size="icon"
								aria-label={t('passkey.deleteAria')}
								onclick={() => deletePasskey(pk.id)}
							>
								<Trash2 />
							</Button>
						</li>
					{/each}
				</ul>
			{/if}
			<div class="flex flex-wrap items-end gap-2">
				<div class="flex min-w-48 flex-1 flex-col gap-2.5">
					<Label class="block" for="passkey-name">{t('passkey.nameLabel')}</Label>
					<Input
						bind:value={deviceName}
						id="passkey-name"
						placeholder={t('passkey.namePlaceholder')}
					/>
				</div>
				<Button onclick={addPasskey} disabled={adding || loading}>
					{#if adding}<LoaderCircle class="animate-spin" />{/if}
					<Fingerprint />
					{t('passkey.add')}
				</Button>
			</div>
		{/if}
	</Card.Content>
</Card.Root>
