<script lang="ts">
	import { Button } from '$lib/components/ui/button';
	import { Input } from '$lib/components/ui/input';
	import { Label } from '$lib/components/ui/label';
	import {
		Card,
		CardContent,
		CardDescription,
		CardHeader,
		CardTitle
	} from '$lib/components/ui/card';
	import { toast } from 'svelte-sonner';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import type { AuthMetadata } from '$lib/api/api';
	import client from '$lib/api';
	import { t } from '$lib/i18n.svelte';

	let forgotPasswordEnabled = $derived(
		(page.data as { loginData?: AuthMetadata }).loginData?.forgot_password_enabled !== false
	);
	let email = $state('');
	let isLoading = $state(false);
	let isSuccess = $state(false);

	async function requestPasswordReset() {
		if (!email) {
			toast.error(t('auth.enterEmail'));
			return;
		}

		isLoading = true;
		const { error } = await client.POST('/api/v1/auth/forgot-password', { body: { email: email } });

		if (error) {
			toast.error(t('auth.resetEmailFailed'));
		} else {
			isSuccess = true;
			toast.success(t('auth.resetEmailSent'));
		}
		isLoading = false;
	}

	const handleSubmit = (event: Event) => {
		event.preventDefault();
		requestPasswordReset();
	};
</script>

<svelte:head>
	<title>{t('auth.forgotPageTitle')}</title>
	<meta content={t('auth.forgotMetaDesc')} name="description" />
</svelte:head>

{#if forgotPasswordEnabled}
	<Card class="mx-auto w-full max-w-sm shadow-lg">
		<CardHeader>
			<CardTitle class="text-2xl">{t('auth.forgotTitle')}</CardTitle>
			<CardDescription>
				{#if isSuccess}
					{t('auth.forgotDescSent')}
				{:else}
					{t('auth.forgotDesc')}
				{/if}
			</CardDescription>
		</CardHeader>
		<CardContent>
			{#if isSuccess}
				<div class="space-y-4">
					<div class="rounded-xl border border-success/20 bg-success/10 p-4 text-center">
						<p class="text-sm font-medium text-success">{t('auth.resetEmailSentTitle')}</p>
					</div>
					<div class="text-center text-sm text-muted-foreground">
						<p>{t('auth.didntReceive')}</p>
						<Button
							variant="link"
							class="h-auto px-1 py-0 text-sm font-normal"
							onclick={() => {
								isSuccess = false;
								email = '';
							}}
						>
							{t('auth.tryAgain')}
						</Button>
					</div>
				</div>
			{:else}
				<form class="grid gap-4" onsubmit={handleSubmit}>
					<div class="grid gap-2">
						<Label for="email">{t('auth.email')}</Label>
						<Input
							id="email"
							type="email"
							placeholder="m@example.com"
							bind:value={email}
							disabled={isLoading}
							required
						/>
					</div>
					<Button type="submit" class="w-full" disabled={isLoading || !email}>
						{#if isLoading}
							{t('auth.sendingResetEmail')}
						{:else}
							{t('auth.sendReset')}
						{/if}
					</Button>
				</form>
			{/if}
			<div class="mt-4 text-center text-sm">
				<a class="font-semibold text-primary hover:underline" href={resolve('/login', {})}>
					{t('auth.backToLogin')}
				</a>
			</div>
		</CardContent>
	</Card>
{:else}
	<Card class="mx-auto w-full max-w-sm shadow-lg">
		<CardHeader>
			<CardTitle class="text-2xl">{t('auth.forgotDisabledTitle')}</CardTitle>
			<CardDescription>{t('auth.forgotDisabledDesc')}</CardDescription>
		</CardHeader>
		<CardContent>
			<div class="text-center text-sm">
				<a class="font-semibold text-primary hover:underline" href={resolve('/login', {})}>
					{t('auth.backToLogin')}
				</a>
			</div>
		</CardContent>
	</Card>
{/if}
