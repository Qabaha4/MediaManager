<script lang="ts">
	import CheckmarkX from '$lib/components/checkmark-x.svelte';
	import * as Table from '$lib/components/ui/table/index.js';
	import { Button } from '$lib/components/ui/button/index.js';
	import { toast } from 'svelte-sonner';
	import * as Dialog from '$lib/components/ui/dialog/index.js';
	import * as AlertDialog from '$lib/components/ui/alert-dialog/index.js';
	import { Label } from '$lib/components/ui/label/index.js';
	import * as RadioGroup from '$lib/components/ui/radio-group/index.js';
	import { Checkbox } from '$lib/components/ui/checkbox/index.js';
	import { Input } from '$lib/components/ui/input/index.js';
	import { invalidateAll } from '$app/navigation';
	import client from '$lib/api';
	import type { UserRead } from '$lib/api/api';
	import { t } from '$lib/i18n.svelte';

	let { users }: { users: UserRead[] } = $props();
	let sortedUsers = $derived(users.sort((a, b) => a.email.localeCompare(b.email)));
	let selectedUser: UserRead | null = $state(null);
	let userToDelete: UserRead | null = $state(null);
	let newPassword: string = $state('');
	let newEmail: string = $state('');
	let dialogOpen = $state(false);
	let deleteDialogOpen = $state(false);
	let createDialogOpen = $state(false);
	let createEmail: string = $state('');
	let createPassword: string = $state('');
	let createIsSuperuser: boolean = $state(false);
	let isCreating: boolean = $state(false);

	function resetCreateForm() {
		createEmail = '';
		createPassword = '';
		createIsSuperuser = false;
	}

	async function createUser() {
		if (isCreating) return;
		isCreating = true;
		try {
			const { error } = await client.POST('/api/v1/users/', {
				body: {
					email: createEmail,
					password: createPassword || null,
					is_superuser: createIsSuperuser,
					is_verified: true
				}
			});
			if (error) {
				toast.error(t('userAdmin.createFailed', { error: String(error.detail ?? error) }));
				return;
			}
			toast.success(t('userAdmin.createSuccess', { email: createEmail }));
			createDialogOpen = false;
			await invalidateAll();
		} finally {
			isCreating = false;
		}
	}

	async function saveUser() {
		if (!selectedUser) return;

		const { error } = await client.PATCH('/api/v1/users/{id}', {
			params: {
				path: {
					id: selectedUser.id
				}
			},
			body: {
				is_verified: selectedUser.is_verified,
				is_active: selectedUser.is_active,
				is_superuser: selectedUser.is_superuser,
				...(newPassword !== '' && { password: newPassword }),
				...(newEmail !== '' && { email: newEmail })
			}
		});

		if (error) {
			toast.error(t('userAdmin.updateFailed', { email: selectedUser.email, error: String(error) }));
		} else {
			toast.success(t('userAdmin.updateSuccess', { email: selectedUser.email }));
			dialogOpen = false;
			selectedUser = null;
			newPassword = '';
			newEmail = '';
		}
		await invalidateAll();
	}

	async function deleteUser() {
		if (!userToDelete) return;

		const { error } = await client.DELETE('/api/v1/users/{id}', {
			params: {
				path: {
					id: userToDelete.id
				}
			}
		});

		if (error) {
			toast.error(t('userAdmin.deleteFailed', { email: userToDelete.email, error: String(error) }));
		} else {
			toast.success(t('userAdmin.deleteSuccess', { email: userToDelete.email }));
			deleteDialogOpen = false;
			userToDelete = null;
		}
		await invalidateAll();
	}
</script>

<div class="mb-4 flex justify-end">
	<Button onclick={() => (createDialogOpen = true)}>{t('userAdmin.addUser')}</Button>
</div>
<Table.Root class="min-w-[44rem]">
	<Table.Caption>{t('userAdmin.caption')}</Table.Caption>
	<Table.Header>
		<Table.Row>
			<Table.Head>{t('auth.email')}</Table.Head>
			<Table.Head>{t('userAdmin.verified')}</Table.Head>
			<Table.Head>{t('userAdmin.active')}</Table.Head>
			<Table.Head>{t('userAdmin.admin')}</Table.Head>
			<Table.Head class="text-end">{t('common.actions')}</Table.Head>
		</Table.Row>
	</Table.Header>
	<Table.Body>
		{#each sortedUsers as user (user.id)}
			<Table.Row>
				<Table.Cell class="min-w-[13rem] font-medium break-all whitespace-normal">
					{user.email}
				</Table.Cell>
				<Table.Cell class="whitespace-nowrap">
					<CheckmarkX state={user.is_verified} />
				</Table.Cell>
				<Table.Cell class="whitespace-nowrap">
					<CheckmarkX state={user.is_active} />
				</Table.Cell>
				<Table.Cell class="whitespace-nowrap">
					<CheckmarkX state={user.is_superuser} />
				</Table.Cell>
				<Table.Cell class="whitespace-nowrap">
					<div class="flex justify-end gap-2">
						<Button
							variant="secondary"
							onclick={() => {
								selectedUser = user;
								dialogOpen = true;
							}}
						>
							{t('userAdmin.edit')}
						</Button>
						<Button
							variant="destructive"
							onclick={() => {
								userToDelete = user;
								deleteDialogOpen = true;
							}}
						>
							{t('userAdmin.delete')}
						</Button>
					</div>
				</Table.Cell>
			</Table.Row>
		{/each}
	</Table.Body>
</Table.Root>
<Dialog.Root bind:open={dialogOpen}>
	<Dialog.Content class="max-w-[600px]">
		<Dialog.Header>
			<Dialog.Title class="mb-1 text-xl font-semibold">{t('userAdmin.editTitle')}</Dialog.Title>
			<Dialog.Description class="mb-4 text-sm">
				{t('userAdmin.editDesc', { email: selectedUser?.email ?? '' })}
			</Dialog.Description>
		</Dialog.Header>
		<div class="space-y-6">
			<!-- Verified -->
			<div>
				<Label class="mb-1 block text-sm font-medium" for="verified"
					>{t('userAdmin.verified')}</Label
				>
				<RadioGroup.Root
					class="flex gap-4"
					onValueChange={(v) => {
						if (selectedUser) selectedUser.is_verified = v === 'true';
					}}
					value={selectedUser?.is_verified ? 'true' : 'false'}
				>
					<div class="flex items-center gap-1">
						<RadioGroup.Item class="accent-green-600" id="verified-true" value="true" />
						<Label class="text-sm" for="verified-true">{t('userAdmin.true')}</Label>
					</div>
					<div class="flex items-center gap-1">
						<RadioGroup.Item class="accent-red-600" id="verified-false" value="false" />
						<Label class="text-sm" for="verified-false">{t('userAdmin.false')}</Label>
					</div>
				</RadioGroup.Root>
			</div>
			<hr />
			<!-- Active -->
			<div>
				<Label class="mb-1 block text-sm font-medium" for="active">{t('userAdmin.active')}</Label>
				<RadioGroup.Root
					class="flex gap-4"
					onValueChange={(v) => {
						if (selectedUser) selectedUser.is_active = v === 'true';
					}}
					value={selectedUser?.is_active ? 'true' : 'false'}
				>
					<div class="flex items-center gap-1">
						<RadioGroup.Item class="accent-green-600" id="active-true" value="true" />
						<Label class="text-sm" for="active-true">{t('userAdmin.true')}</Label>
					</div>
					<div class="flex items-center gap-1">
						<RadioGroup.Item class="accent-red-600" id="active-false" value="false" />
						<Label class="text-sm" for="active-false">{t('userAdmin.false')}</Label>
					</div>
				</RadioGroup.Root>
			</div>
			<hr />
			<!-- Super User -->
			<div>
				<Label class="mb-1 block text-sm font-medium" for="superuser">{t('userAdmin.admin')}</Label>
				<RadioGroup.Root
					class="flex gap-4"
					onValueChange={(v) => {
						if (selectedUser) selectedUser.is_superuser = v === 'true';
					}}
					value={selectedUser?.is_superuser ? 'true' : 'false'}
				>
					<div class="flex items-center gap-1">
						<RadioGroup.Item class="accent-green-600" id="superuser-true" value="true" />
						<Label class="text-sm" for="superuser-true">{t('userAdmin.true')}</Label>
					</div>
					<div class="flex items-center gap-1">
						<RadioGroup.Item class="accent-red-600" id="superuser-false" value="false" />
						<Label class="text-sm" for="superuser-false">{t('userAdmin.false')}</Label>
					</div>
				</RadioGroup.Root>
			</div>
			<!-- Email -->
			<div>
				<Label class="mb-1 block text-sm font-medium" for="email">{t('auth.email')}</Label>
				<Input
					bind:value={newEmail}
					class="w-full"
					id="email"
					placeholder={selectedUser?.email}
					type="email"
				/>
			</div>
			<!-- Password -->
			<div>
				<Label class="mb-1 block text-sm font-medium" for="password">{t('auth.password')}</Label>
				<Input
					bind:value={newPassword}
					class="w-full"
					id="password"
					placeholder={t('userSettings.passwordPlaceholder')}
					type="password"
				/>
			</div>
		</div>
		<div class="mt-8 flex justify-end gap-2">
			<Button onclick={() => (dialogOpen = false)} variant="outline">{t('common.cancel')}</Button>
			<Button onclick={() => saveUser()} variant="destructive">{t('common.save')}</Button>
		</div>
	</Dialog.Content>
</Dialog.Root>
<AlertDialog.Root bind:open={deleteDialogOpen}>
	<AlertDialog.Content>
		<AlertDialog.Header>
			<AlertDialog.Title>{t('userAdmin.deleteTitle')}</AlertDialog.Title>
			<AlertDialog.Description>
				{t('userAdmin.deleteConfirmPrefix')} <strong>{userToDelete?.email}</strong>{t(
					'userAdmin.deleteConfirmSuffix'
				)}
			</AlertDialog.Description>
		</AlertDialog.Header>
		<AlertDialog.Footer>
			<AlertDialog.Cancel
				onclick={() => {
					deleteDialogOpen = false;
					userToDelete = null;
				}}>{t('common.cancel')}</AlertDialog.Cancel
			>
			<AlertDialog.Action
				onclick={() => deleteUser()}
				class="bg-destructive text-destructive-foreground hover:bg-destructive/90"
				>{t('userAdmin.delete')}</AlertDialog.Action
			>
		</AlertDialog.Footer>
	</AlertDialog.Content>
</AlertDialog.Root>
<Dialog.Root
	open={createDialogOpen}
	onOpenChange={(open) => {
		createDialogOpen = open;
		if (!open) resetCreateForm();
	}}
>
	<Dialog.Content class="max-w-[500px]">
		<Dialog.Header>
			<Dialog.Title class="mb-1 text-xl font-semibold">{t('userAdmin.createTitle')}</Dialog.Title>
			<Dialog.Description class="mb-4 text-sm">
				{t('userAdmin.createDesc')}
			</Dialog.Description>
		</Dialog.Header>
		<div class="space-y-4">
			<div>
				<Label class="mb-1 block text-sm font-medium" for="create-email">{t('auth.email')}</Label>
				<Input
					bind:value={createEmail}
					class="w-full"
					id="create-email"
					placeholder="user@example.com"
					required
					type="email"
				/>
			</div>
			<div>
				<Label class="mb-1 block text-sm font-medium" for="create-password"
					>{t('auth.password')}</Label
				>
				<Input
					bind:value={createPassword}
					class="w-full"
					id="create-password"
					placeholder={t('userAdmin.oidcPasswordPlaceholder')}
					type="password"
				/>
			</div>
			<div class="flex items-center gap-2">
				<Checkbox bind:checked={createIsSuperuser} id="create-superuser" />
				<Label class="text-sm" for="create-superuser">{t('userAdmin.administrator')}</Label>
			</div>
		</div>
		<div class="mt-8 flex justify-end gap-2">
			<Button onclick={() => (createDialogOpen = false)} variant="outline"
				>{t('common.cancel')}</Button
			>
			<Button onclick={() => createUser()} disabled={!createEmail || isCreating}>
				{isCreating ? t('userAdmin.creating') : t('userAdmin.create')}
			</Button>
		</div>
	</Dialog.Content>
</Dialog.Root>
