<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import * as Card from '$lib/components/ui/card';
	import { Input } from '$lib/components/ui/input';
	import { Label } from '$lib/components/ui/label';
	import { toast } from 'svelte-sonner';
	import * as Alert from '$lib/components/ui/alert';
	import AlertCircleIcon from '@lucide/svelte/icons/alert-circle';
	import LoadingBar from '$lib/components/loading-bar.svelte';
	import CheckCircle2Icon from '@lucide/svelte/icons/check-circle-2';
	import { handleOauth } from '$lib/utils.ts';
	import client from '$lib/api';
	import { resolve } from '$app/paths';
	import { t } from '$lib/i18n.svelte';

	let email = $state('');
	let password = $state('');
	let errorMessage = $state('');
	let successMessage = $state('');
	let isLoading = $state(false);
	let confirmPassword = $state('');
	let {
		oauthProviderNames
	}: {
		oauthProviderNames: string[];
	} = $props();

	async function handleSignup(event: Event) {
		event.preventDefault();

		isLoading = true;
		errorMessage = '';
		successMessage = '';
		const { response } = await client.POST('/api/v1/auth/register', {
			body: {
				email: email,
				password: password,
				is_active: null,
				is_superuser: null,
				is_verified: null
			}
		});
		isLoading = false;

		if (response.ok) {
			successMessage = t('auth.registrationSuccess');
			toast.success(successMessage);
		} else {
			toast.error(t('auth.registrationFailed'));
		}
	}
</script>

<Card.Root
	class="mx-auto w-full max-w-sm overflow-hidden bg-card shadow-[0_32px_70px_-40px_oklch(0_0_0/0.65)] sm:max-w-md"
>
	<div
		class="h-1 w-full bg-gradient-to-r from-transparent via-brand to-transparent"
		aria-hidden="true"
	></div>
	<Card.Header class="gap-1.5 p-6 pb-0 sm:p-7 sm:pb-0">
		<Card.Title class="text-[1.9rem] leading-none font-bold">{t('auth.signupTitle')}</Card.Title>
		<Card.Description>{t('auth.signupSubtitle')}</Card.Description>
	</Card.Header>
	<Card.Content class="p-6 sm:p-7">
		<form class="grid gap-4" onsubmit={handleSignup}>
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
				<Label for="password">{t('auth.password')}</Label>
				<Input
					autocomplete="new-password"
					bind:value={password}
					id="password"
					required
					type="password"
				/>
			</div>
			<div class="grid gap-2">
				<Label for="confirm-password">{t('auth.confirmPassword')}</Label>
				<Input
					autocomplete="new-password"
					bind:value={confirmPassword}
					id="confirm-password"
					required
					type="password"
				/>
			</div>
			{#if errorMessage}
				<Alert.Root variant="destructive">
					<AlertCircleIcon class="size-4" />
					<Alert.Title>{t('auth.error')}</Alert.Title>
					<Alert.Description>{errorMessage}</Alert.Description>
				</Alert.Root>
			{/if}
			{#if successMessage}
				<Alert.Root variant="default">
					<CheckCircle2Icon class="size-4" />
					<Alert.Title>{t('auth.success')}</Alert.Title>
					<Alert.Description>{successMessage}</Alert.Description>
				</Alert.Root>
			{/if}
			{#if isLoading}
				<LoadingBar />
			{/if}
			<Button
				class="w-full"
				disabled={isLoading || password !== confirmPassword || password === ''}
				type="submit"
				>{t('auth.createAccountButton')}
			</Button>
		</form>
		{#each oauthProviderNames as name (name)}
			<div
				class="relative mt-5 text-center text-xs text-muted-foreground after:absolute after:inset-0 after:top-1/2 after:z-0 after:flex after:items-center after:border-t after:border-border"
			>
				<span class="relative z-10 bg-card px-3">{t('auth.orContinueWith')}</span>
			</div>
			<Button class="mt-4 w-full" onclick={() => handleOauth()} variant="outline">
				{t('auth.signUpWith', { provider: name })}
			</Button>
		{/each}
		<div class="mt-5 text-center text-sm">
			<span class="text-muted-foreground">{t('auth.alreadyHaveAccount')}</span>
			<Button href={resolve('/login/', {})} variant="link" class="h-auto px-1 py-0 font-semibold">
				{t('auth.login')}
			</Button>
		</div>
	</Card.Content>
</Card.Root>
