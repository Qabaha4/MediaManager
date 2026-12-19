<script lang="ts">
	import { UserCheck } from 'lucide-svelte';
	import { Button } from '$lib/components/ui/button/index.js';
	import { handleLogout } from '$lib/utils.ts';
	import { t } from '$lib/i18n.svelte';
</script>

<svelte:head>
	<title>{t('auth.verifyPageTitle')}</title>
	<meta content={t('auth.verifyMetaDesc')} name="description" />
</svelte:head>

<div class="absolute end-4 top-4">
	<Button onclick={() => handleLogout()} variant="outline">{t('auth.logout')}</Button>
</div>
<div class="mx-auto w-full max-w-md text-center">
	<div class="mb-6">
		<UserCheck class="mx-auto h-16 w-16 text-primary" />
	</div>
	<h1 class="mt-4 text-3xl font-bold tracking-tight text-foreground sm:text-4xl">
		{t('auth.pendingActivation')}
	</h1>
	<p class="mt-4 text-lg text-muted-foreground">
		{t('auth.pendingActivationDesc')}
	</p>
	<div class="mt-8">
		<Button onclick={() => handleLogout()}>{t('auth.logout')}</Button>
	</div>
	<p class="end mt-10 text-sm text-muted-foreground">
		{t('auth.contactAdmin')}
	</p>
</div>
