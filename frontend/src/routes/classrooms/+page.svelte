<script lang="ts">
	import { onMount } from 'svelte';
	import { getClasses } from '$lib/api/classrooms';

	type ClassSummary = {
		id: number;
		name: string;
		students_count: number;
		average: number;
	};

	let loading = $state(true);
	let classes = $state<ClassSummary[]>([]);

	const teacher = {
		name: 'Mrs. Bennani',
		role: 'Teacher',
		initials: 'MB'
	};

	const today = new Date().toLocaleDateString('en-GB', {
		weekday: 'long',
		day: 'numeric',
		month: 'long',
		year: 'numeric'
	});

	let profileMenuOpen = $state(false);

	const navItems = [
		{ href: '/dashboard', label: 'Dashboard' },
		{ href: '/classes', label: 'My Classes', active: true },
		{ href: '/students', label: 'Students' },
		{ href: '/grades', label: 'Grades' },
		{ href: '/analytics', label: 'Analytics' },
		{ href: '/reports', label: 'Reports' },
		{ href: '/settings', label: 'Settings' }
	];

	function averageTone(average: number) {
		if (average >= 16) return 'text-indigo-600';
		if (average >= 14) return 'text-blue-600';
		if (average >= 10) return 'text-amber-500';
		return 'text-red-500';
	}

	onMount(async () => {
		try {
			classes = await getClasses();
		} catch (error) {
			console.error(error);
		} finally {
			loading = false;
		}
	});
</script>

<div class="flex min-h-screen bg-slate-50">
	<!-- Sidebar -->
	<aside class="flex w-60 flex-shrink-0 flex-col border-r border-slate-200 bg-white">
		<div class="flex h-16 items-center gap-2 border-b border-slate-200 px-5">
			<div
				class="flex h-7 w-7 items-center justify-center rounded-md bg-blue-600 text-sm font-semibold text-white"
			>
				E
			</div>
			<span class="text-[15px] font-semibold text-slate-900">EduFlow</span>
		</div>

		<nav class="flex-1 space-y-0.5 px-3 py-4">
			{#each navItems as item}
				<a
					href={item.href}
					class="flex items-center rounded-lg px-3 py-2 text-[13.5px] font-medium transition-colors
						{item.active
						? 'bg-blue-50 text-blue-600'
						: 'text-slate-500 hover:bg-slate-50 hover:text-slate-900'}"
				>
					{item.label}
				</a>
			{/each}
		</nav>

		<div class="border-t border-slate-200 p-3">
			<a
				href="/logout"
				class="mb-2 flex items-center rounded-lg px-3 py-2 text-[13.5px] font-medium text-slate-500 hover:bg-slate-50 hover:text-slate-900"
			>
				Logout
			</a>
			<div class="flex items-center gap-2.5 rounded-lg px-3 py-2">
				<div
					class="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-indigo-600 text-xs font-semibold text-white"
				>
					{teacher.initials}
				</div>
				<div class="min-w-0">
					<p class="truncate text-[13px] font-medium text-slate-900">{teacher.name}</p>
					<p class="text-[12px] text-slate-500">{teacher.role}</p>
				</div>
			</div>
		</div>
	</aside>

	<!-- Main -->
	<div class="flex min-w-0 flex-1 flex-col">
		<!-- Header -->
		<header
			class="flex h-16 flex-shrink-0 items-center justify-between border-b border-slate-200 bg-white px-8"
		>
			<div>
				<h1 class="text-[15px] font-semibold text-slate-900">My Classes</h1>
				<p class="text-[12.5px] text-slate-500">{today}</p>
			</div>

			<div class="relative">
				<button
					onclick={() => (profileMenuOpen = !profileMenuOpen)}
					class="flex items-center gap-2 rounded-lg border border-slate-200 py-1.5 pl-1.5 pr-3 hover:bg-slate-50"
				>
					<div
						class="flex h-7 w-7 items-center justify-center rounded-full bg-indigo-600 text-[11px] font-semibold text-white"
					>
						{teacher.initials}
					</div>
					<span class="text-[13px] font-medium text-slate-700">{teacher.name}</span>
					<svg
						width="14"
						height="14"
						viewBox="0 0 24 24"
						fill="none"
						stroke="currentColor"
						stroke-width="2"
					>
						<path d="m6 9 6 6 6-6" />
					</svg>
				</button>

				{#if profileMenuOpen}
					<div
						class="absolute right-0 z-10 mt-2 w-48 rounded-xl border border-slate-200 bg-white p-1.5 shadow-lg"
					>
						<a
							href="/settings"
							class="block rounded-lg px-3 py-2 text-[13px] text-slate-700 hover:bg-slate-50"
						>
							Settings
						</a>
						<a
							href="/logout"
							class="block rounded-lg px-3 py-2 text-[13px] text-slate-700 hover:bg-slate-50"
						>
							Logout
						</a>
					</div>
				{/if}
			</div>
		</header>

		<!-- Content -->
		<main class="flex-1 overflow-y-auto px-8 py-7">
			{#if loading}
				<div class="flex items-center justify-center py-24 text-slate-500">
					<div
						class="mr-3 h-4 w-4 animate-spin rounded-full border-2 border-slate-200 border-t-blue-600"
					></div>
					<span class="text-[13.5px]">Loading your classes…</span>
				</div>
			{:else if classes.length === 0}
				<div class="rounded-xl border border-dashed border-slate-300 bg-white py-20 text-center">
					<p class="text-[14px] font-medium text-slate-700">No classes assigned yet</p>
					<p class="mt-1 text-[13px] text-slate-500">
						Classes you're assigned to will appear here.
					</p>
				</div>
			{:else}
				<section class="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-3">
					{#each classes as klass}
						<div class="flex flex-col rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
							<div class="flex items-start justify-between">
								<div>
									<h2 class="text-[15px] font-semibold text-slate-900">{klass.name}</h2>
									<p class="mt-0.5 text-[12.5px] text-slate-500">
										{klass.students_count} student{klass.students_count === 1 ? '' : 's'}
									</p>
								</div>
								<div
									class="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-50 text-blue-600"
								>
									<svg
										width="16"
										height="16"
										viewBox="0 0 24 24"
										fill="none"
										stroke="currentColor"
										stroke-width="2"
									>
										<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z" />
										<path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z" />
									</svg>
								</div>
							</div>

							<div class="mt-6 flex items-end justify-between border-t border-slate-100 pt-5">
								<div>
									<p class="text-[12px] font-medium text-slate-500">Class average</p>
									<p
										class="mt-1 text-[22px] font-semibold leading-none {averageTone(klass.average)}"
									>
										{klass.average}<span class="text-[13px] font-medium text-slate-400">/20</span>
									</p>
								</div>
								<a
									href={`/classes/${klass.id}/students`}
									class="rounded-lg border border-slate-200 px-3.5 py-2 text-[13px] font-medium text-slate-700 hover:border-slate-300 hover:bg-slate-50"
								>
									View Students
								</a>
							</div>
						</div>
					{/each}
				</section>
			{/if}
		</main>
	</div>
</div>
