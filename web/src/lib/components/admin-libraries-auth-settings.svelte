<script lang="ts">
	import { onMount } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { LoaderCircle, Plus, Trash2 } from 'lucide-svelte';
	import client from '$lib/api';
	import * as Card from '$lib/components/ui/card/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import { Switch } from '$lib/components/ui/switch/index.js';
	import { t } from '$lib/i18n.svelte';

	let loading = $state(true);

	// Libraries
	let tvLibraries = $state<{ name: string; path: string }[]>([]);
	let movieLibraries = $state<{ name: string; path: string }[]>([]);
	let libsSaving = $state(false);

	// Auth
	let registrationEnabled = $state(false);
	let emailPasswordResets = $state(false);
	let forgotPasswordEnabled = $state(true);
	let oidcEnabled = $state(false);
	let oidcClientId = $state('');
	let oidcClientSecret = $state('');
	let oidcSecretSet = $state(false);
	let oidcEndpoint = $state('');
	let oidcName = $state('OpenID');
	let authSaving = $state(false);

	async function load() {
		const { data, error } = await client.GET('/api/v1/admin/config/integrations');
		if (error || !data) {
			toast.error(t('libAuth.loadFailed'));
			loading = false;
			return;
		}
		tvLibraries = data.libraries.tv_libraries.map((l) => ({ ...l }));
		movieLibraries = data.libraries.movie_libraries.map((l) => ({ ...l }));
		registrationEnabled = data.auth.registration_enabled;
		emailPasswordResets = data.auth.email_password_resets;
		forgotPasswordEnabled = data.auth.forgot_password_enabled !== false;
		oidcEnabled = data.auth.oidc_enabled;
		oidcClientId = data.auth.oidc_client_id;
		oidcSecretSet = data.auth.oidc_client_secret_set;
		oidcEndpoint = data.auth.oidc_configuration_endpoint;
		oidcName = data.auth.oidc_name;
		loading = false;
	}

	async function saveLibraries() {
		libsSaving = true;
		const { error } = await client.PUT('/api/v1/admin/config/libraries', {
			body: {
				tv_libraries: tvLibraries
					.filter((l) => l.name.trim() && l.path.trim())
					.map((l) => ({ name: l.name.trim(), path: l.path.trim() })),
				movie_libraries: movieLibraries
					.filter((l) => l.name.trim() && l.path.trim())
					.map((l) => ({ name: l.name.trim(), path: l.path.trim() }))
			}
		});
		libsSaving = false;
		if (error) return toast.error(t('libAuth.libsSaveFailed'));
		toast.success(t('libAuth.libsSaved'));
	}

	async function saveAuth() {
		authSaving = true;
		const { data, error } = await client.PUT('/api/v1/admin/config/auth', {
			body: {
				registration_enabled: registrationEnabled,
				email_password_resets: emailPasswordResets,
				forgot_password_enabled: forgotPasswordEnabled,
				oidc_enabled: oidcEnabled,
				oidc_client_id: oidcClientId,
				oidc_client_secret: oidcClientSecret || undefined,
				oidc_configuration_endpoint: oidcEndpoint,
				oidc_name: oidcName
			}
		});
		authSaving = false;
		if (error || !data) return toast.error(t('libAuth.authSaveFailed'));
		oidcClientSecret = '';
		oidcSecretSet = data.auth.oidc_client_secret_set;
		toast.success(t('libAuth.authSaved'));
	}

	onMount(load);
</script>

<Card.Root id="libraries">
	<Card.Header>
		<Card.Title>{t('libAuth.mediaLibsTitle')}</Card.Title>
		<Card.Description>
			{t('libAuth.mediaLibsDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-8">
		<section class="space-y-3">
			<h3 class="font-semibold">{t('libAuth.tvLibs')}</h3>
			{#each tvLibraries as lib, i (i)}
				<div class="grid items-end gap-3 rounded-xl border p-3 sm:grid-cols-[1fr_2fr_auto]">
					<div class="space-y-1.5">
						<Label for={`tvlib-name-${i}`}>{t('admin.name')}</Label>
						<Input
							bind:value={lib.name}
							id={`tvlib-name-${i}`}
							placeholder="Live Action"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`tvlib-path-${i}`}>{t('admin.path')}</Label>
						<Input
							bind:value={lib.path}
							id={`tvlib-path-${i}`}
							placeholder="/data/tv/live-action"
							disabled={loading}
						/>
					</div>
					<Button
						variant="ghost"
						size="icon"
						aria-label={t('libAuth.deleteTvLib')}
						onclick={() => (tvLibraries = tvLibraries.filter((_, j) => j !== i))}
					>
						<Trash2 />
					</Button>
				</div>
			{:else}
				<p class="text-sm text-muted-foreground">{t('libAuth.noTvLibs')}</p>
			{/each}
			<Button
				variant="outline"
				disabled={loading}
				onclick={() => (tvLibraries = [...tvLibraries, { name: '', path: '' }])}
			>
				<Plus />
				{t('libAuth.addTvLib')}
			</Button>
		</section>

		<section class="space-y-3">
			<h3 class="font-semibold">{t('libAuth.movieLibs')}</h3>
			{#each movieLibraries as lib, i (i)}
				<div class="grid items-end gap-3 rounded-xl border p-3 sm:grid-cols-[1fr_2fr_auto]">
					<div class="space-y-1.5">
						<Label for={`movlib-name-${i}`}>{t('admin.name')}</Label>
						<Input
							bind:value={lib.name}
							id={`movlib-name-${i}`}
							placeholder="Documentary"
							disabled={loading}
						/>
					</div>
					<div class="space-y-1.5">
						<Label for={`movlib-path-${i}`}>{t('admin.path')}</Label>
						<Input
							bind:value={lib.path}
							id={`movlib-path-${i}`}
							placeholder="/data/movies/documentary"
							disabled={loading}
						/>
					</div>
					<Button
						variant="ghost"
						size="icon"
						aria-label={t('libAuth.deleteMovieLib')}
						onclick={() => (movieLibraries = movieLibraries.filter((_, j) => j !== i))}
					>
						<Trash2 />
					</Button>
				</div>
			{:else}
				<p class="text-sm text-muted-foreground">{t('libAuth.noMovieLibs')}</p>
			{/each}
			<Button
				variant="outline"
				disabled={loading}
				onclick={() => (movieLibraries = [...movieLibraries, { name: '', path: '' }])}
			>
				<Plus />
				{t('libAuth.addMovieLib')}
			</Button>
		</section>

		<Button onclick={saveLibraries} disabled={loading || libsSaving}>
			{#if libsSaving}<LoaderCircle class="animate-spin" />{/if}
			{t('libAuth.saveLibs')}
		</Button>
	</Card.Content>
</Card.Root>

<Card.Root id="auth-settings">
	<Card.Header>
		<Card.Title>{t('libAuth.authTitle')}</Card.Title>
		<Card.Description>
			{t('libAuth.authDesc')}
		</Card.Description>
	</Card.Header>
	<Card.Content class="space-y-4">
		<div class="flex flex-wrap gap-x-8 gap-y-3">
			<div class="flex items-center gap-3">
				<Switch bind:checked={registrationEnabled} id="auth-registration" disabled={loading} />
				<Label for="auth-registration">{t('libAuth.allowRegistration')}</Label>
			</div>
			<div class="flex items-center gap-3">
				<Switch bind:checked={forgotPasswordEnabled} id="auth-forgot-password" disabled={loading} />
				<Label for="auth-forgot-password">{t('libAuth.forgotPasswordEnabled')}</Label>
			</div>
			<div class="flex items-center gap-3">
				<Switch bind:checked={emailPasswordResets} id="auth-resets" disabled={loading} />
				<Label for="auth-resets">{t('libAuth.emailResets')}</Label>
			</div>
			<div class="flex items-center gap-3">
				<Switch bind:checked={oidcEnabled} id="auth-oidc-enabled" disabled={loading} />
				<Label for="auth-oidc-enabled">{t('libAuth.enableOidc')}</Label>
			</div>
		</div>
		<div class="grid gap-4 sm:grid-cols-2">
			<div class="space-y-1.5">
				<Label for="oidc-name">{t('libAuth.providerName')}</Label>
				<Input bind:value={oidcName} id="oidc-name" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="oidc-endpoint">{t('libAuth.configEndpoint')}</Label>
				<Input
					bind:value={oidcEndpoint}
					id="oidc-endpoint"
					placeholder="https://openid.example.com/.well-known/openid-configuration"
					disabled={loading}
				/>
			</div>
			<div class="space-y-1.5">
				<Label for="oidc-client-id">{t('libAuth.clientId')}</Label>
				<Input bind:value={oidcClientId} id="oidc-client-id" disabled={loading} />
			</div>
			<div class="space-y-1.5">
				<Label for="oidc-client-secret">{t('libAuth.clientSecret')}</Label>
				<Input
					bind:value={oidcClientSecret}
					id="oidc-client-secret"
					type="password"
					autocomplete="new-password"
					placeholder={oidcSecretSet ? t('admin.keepCurrent') : t('libAuth.clientSecret')}
					disabled={loading}
				/>
			</div>
		</div>
		<Button onclick={saveAuth} disabled={loading || authSaving}>
			{#if authSaving}<LoaderCircle class="animate-spin" />{/if}
			{t('libAuth.saveAuth')}
		</Button>
	</Card.Content>
</Card.Root>
