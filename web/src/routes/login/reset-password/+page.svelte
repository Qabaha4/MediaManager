<script lang="ts">
	import { page } from '$app/state';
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
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';
	import client from '$lib/api';
	import type { AuthMetadata } from '$lib/api/api';
	import { resolve } from '$app/paths';
	import { t } from '$lib/i18n.svelte';

	let forgotPasswordEnabled = $derived(
		(page.data as { loginData?: AuthMetadata }).loginData?.forgot_password_enabled !== false
	);
	let newPassword = $state('');
	let confirmPassword = $state('');
	let isLoading = $state(false);
	let resetToken = $derived(page.data.token);

	onMount(() => {
		if (!forgotPasswordEnabled) return;
		if (!resetToken) {
			toast.error(t('auth.invalidToken'));
			goto(resolve('/login', {}));
		}
	});

	async function resetPassword() {
		if (newPassword !== confirmPassword) {
			toast.error(t('auth.passwordsMismatch'));
			return;
		}

		if (!resetToken) {
			toast.error(t('auth.invalidToken'));
			return;
		}

		isLoading = true;

		const { response } = await client.POST('/api/v1/auth/reset-password', {
			body: {
				password: newPassword,
				token: resetToken
			}
		});

		if (response.ok) {
			toast.success(t('auth.resetSuccess'));
			goto(resolve('/login', {}));
		} else {
			toast.error(t('auth.resetFailed'));
		}
		isLoading = false;
	}

	const handleSubmit = (event: Event) => {
		event.preventDefault();
		resetPassword();
	};
</script>

<svelte:head>
	<title>{t('auth.resetPageTitle')}</title>
	<meta content={t('auth.resetMetaDesc')} name="description" />
</svelte:head>

{#if forgotPasswordEnabled}
	<Card class="mx-auto w-full max-w-sm shadow-lg">
		<CardHeader>
			<CardTitle class="text-2xl">{t('auth.reset')}</CardTitle>
			<CardDescription>{t('auth.resetDesc')}</CardDescription>
		</CardHeader>
		<CardContent>
			<form class="grid gap-4" onsubmit={handleSubmit}>
				<div class="grid gap-2">
					<Label for="new-password">{t('auth.newPassword')}</Label>
					<Input
						bind:value={newPassword}
						disabled={isLoading}
						id="new-password"
						minlength={1}
						placeholder={t('auth.newPasswordPlaceholder')}
						required
						type="password"
					/>
				</div>
				<div class="grid gap-2">
					<Label for="confirm-password">{t('auth.confirmPassword')}</Label>
					<Input
						bind:value={confirmPassword}
						disabled={isLoading}
						id="confirm-password"
						minlength={1}
						placeholder={t('auth.confirmNewPasswordPlaceholder')}
						required
						type="password"
					/>
				</div>
				<Button
					class="w-full"
					disabled={isLoading || !newPassword || !confirmPassword}
					type="submit"
				>
					{#if isLoading}
						{t('auth.resettingPassword')}
					{:else}
						{t('auth.reset')}
					{/if}
				</Button>
			</form>
			<div class="mt-4 text-center text-sm">
				<a class="font-semibold text-primary hover:underline" href={resolve('/login', {})}>
					{t('auth.backToLogin')}
				</a>
				<span class="mx-2 text-muted-foreground">•</span>
				<a class="text-primary hover:underline" href={resolve('/login/forgot-password', {})}>
					{t('auth.requestNewResetLink')}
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
