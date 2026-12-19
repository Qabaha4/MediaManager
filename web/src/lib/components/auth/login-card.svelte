<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import * as Card from '$lib/components/ui/card';
	import { Input } from '$lib/components/ui/input';
	import { Label } from '$lib/components/ui/label';
	import { goto } from '$app/navigation';
	import { toast } from 'svelte-sonner';
	import * as Alert from '$lib/components/ui/alert';
	import AlertCircleIcon from '@lucide/svelte/icons/alert-circle';
	import LoadingBar from '$lib/components/loading-bar.svelte';
	import client from '$lib/api';
	import { handleOauth } from '$lib/utils.ts';
	import { resolve } from '$app/paths';
	import { Fingerprint } from 'lucide-svelte';
	import { credentialToJSON, decodeOptions, passkeySupported } from '$lib/passkey';
	import { t } from '$lib/i18n.svelte';
	import * as Tooltip from '$lib/components/ui/tooltip/index.js';

	let {
		oauthProviderNames,
		registrationEnabled,
		forgotPasswordEnabled = true
	}: {
		oauthProviderNames: string[];
		registrationEnabled: boolean;
		forgotPasswordEnabled?: boolean;
	} = $props();

	let email = $state('');
	let password = $state('');
	let errorMessage = $state('');
	let successMessage = $state('');
	let isLoading = $state(false);

	async function handleLogin(event: Event) {
		event.preventDefault();

		isLoading = true;
		errorMessage = '';
		successMessage = '';

		const { error, response } = await client.POST('/api/v1/auth/cookie/login', {
			body: {
				username: email,
				password: password,
				scope: ''
			},
			headers: {
				'Content-Type': 'application/x-www-form-urlencoded'
			}
		});
		isLoading = false;

		if (!error) {
			console.log('Login successful!');
			console.log('Received User Data: ', response);
			successMessage = t('auth.loginSuccess');
			toast.success(successMessage);
			await goto(resolve('/dashboard', {}));
		} else {
			toast.error(t('auth.loginFailed'));
			errorMessage = t('auth.loginFailedDesc');
		}
	}

	async function handlePasskeyLogin() {
		if (!passkeySupported) return;
		isLoading = true;
		errorMessage = '';
		successMessage = '';
		try {
			const { data, error } = await client.POST('/api/v1/auth/passkey/login/options');
			if (error || !data) throw new Error('passkey options failed');
			const credential = await navigator.credentials.get({
				// eslint-disable-next-line @typescript-eslint/no-explicit-any
				publicKey: decodeOptions(data.options as Record<string, unknown>) as any
			});
			if (!credential) throw new Error('cancelled');
			const { error: verifyError } = await client.POST('/api/v1/auth/passkey/login/verify', {
				body: { state: data.state, credential: credentialToJSON(credential) as never }
			});
			if (verifyError) throw new Error('verify failed');
			successMessage = t('auth.loginSuccess');
			toast.success(successMessage);
			await goto(resolve('/dashboard', {}));
		} catch (err) {
			const name = err instanceof Error ? err.name : '';
			if (name !== 'NotAllowedError' && (err as Error)?.message !== 'cancelled') {
				toast.error(t('auth.passkeyFailed'));
				errorMessage = t('auth.passkeyFailedDesc');
			}
		}
		isLoading = false;
	}
</script>

<div class="relative">
	<Card.Root
		class="mx-auto w-full max-w-sm overflow-hidden bg-card shadow-[0_32px_70px_-40px_oklch(0_0_0/0.65)] sm:max-w-md"
	>
		<div
			class="h-1 w-full bg-gradient-to-r from-transparent via-brand to-transparent"
			aria-hidden="true"
		></div>
		<Card.Header class="gap-1.5 p-6 pb-0 sm:p-7 sm:pb-0">
			<Card.Title class="text-[1.9rem] leading-none font-bold">{t('auth.loginTitle')}</Card.Title>
			<Card.Description>{t('auth.signInSubtitle')}</Card.Description>
		</Card.Header>
		<Card.Content class="p-6 sm:p-7">
			<form class="grid gap-4" onsubmit={handleLogin}>
				<div class="grid gap-2">
					<Label for="email">{t('auth.email')}</Label>
					<Input
						autocomplete="email"
						bind:value={email}
						id="email"
						placeholder="m@example.com"
						required
						type="email"
					/>
				</div>
				<div class="grid gap-2">
					<div class="flex items-center justify-between gap-2">
						<Label for="password">{t('auth.password')}</Label>
						{#if forgotPasswordEnabled}
							<a
								class="text-sm text-muted-foreground underline-offset-4 transition-colors hover:text-foreground hover:underline"
								href={resolve('/login/forgot-password', {})}
							>
								{t('auth.forgot')}
							</a>
						{/if}
					</div>
					<Input
						autocomplete="current-password"
						bind:value={password}
						id="password"
						required
						type="password"
					/>
				</div>

				{#if errorMessage}
					<Alert.Root variant="destructive">
						<AlertCircleIcon class="size-4" />
						<Alert.Title>{t('auth.signInFailed')}</Alert.Title>
						<Alert.Description>{errorMessage}</Alert.Description>
					</Alert.Root>
				{/if}

				{#if successMessage}
					<Alert.Root variant="default">
						<Alert.Title>{t('auth.signedIn')}</Alert.Title>
						<Alert.Description>{successMessage}</Alert.Description>
					</Alert.Root>
				{/if}

				{#if isLoading}
					<LoadingBar />
				{/if}
				<div class="mt-1 flex items-center gap-2">
					<Button class="min-w-0 flex-1" disabled={isLoading} type="submit">
						{t('auth.login')}
					</Button>
					{#if passkeySupported}
						<Tooltip.Root>
							<Tooltip.Trigger>
								{#snippet child({ props })}
									<Button
										{...props}
										type="button"
										variant="outline"
										size="icon"
										class="size-10 shrink-0"
										disabled={isLoading}
										onclick={handlePasskeyLogin}
										aria-label={t('auth.passkey')}
										title={t('auth.passkey')}
									>
										<Fingerprint class="size-[1.15rem]" />
									</Button>
								{/snippet}
							</Tooltip.Trigger>
							<Tooltip.Content side="top">{t('auth.passkey')}</Tooltip.Content>
						</Tooltip.Root>
					{/if}
				</div>
			</form>
			{#each oauthProviderNames as name (name)}
				<div
					class="relative mt-5 text-center text-xs text-muted-foreground after:absolute after:inset-0 after:top-1/2 after:z-0 after:flex after:items-center after:border-t after:border-border"
				>
					<span class="relative z-10 bg-card px-3">{t('auth.orContinueWith')}</span>
				</div>
				<Button class="mt-4 w-full" onclick={() => handleOauth()} variant="outline">
					{t('auth.signInWith', { provider: name })}
				</Button>
			{/each}
			{#if registrationEnabled}
				<div class="mt-5 text-center text-sm">
					<span class="text-muted-foreground">{t('auth.newHere')}</span>
					<Button
						href={resolve('/login/signup/', {})}
						variant="link"
						class="h-auto px-1 py-0 font-semibold"
					>
						{t('auth.createAccount')}
					</Button>
				</div>
			{/if}
		</Card.Content>
	</Card.Root>
</div>
