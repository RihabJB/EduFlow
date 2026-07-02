<script lang="ts">
	import { onMount } from 'svelte';
	import { getDashboard } from '$lib/api/dashboard';
	import { getTopStudents, getSupportStudents } from '$lib/api/classrooms';
	import PerformanceChart from '$lib/components/PerformanceChart.svelte';
	import { getSubjectPerformance } from '$lib/api/subjects';
	import { getDistribution } from '$lib/api/classrooms';

	type Distribution = {
		excellent: number;
		good: number;
		average: number;
		support: number;
	};

	type SubjectPerformance = {
		subject: string;
		average: number;
	};

	type DashboardStats = {
		students_count: number;
		classrooms_count: number;
		subjects_count: number;
		overall_average: number;
	};

	type StudentAnalytics = {
		student: string;
		average: number;
	};

	let loading = $state(true);

	let dashboard = $state<DashboardStats>({
		students_count: 0,
		classrooms_count: 0,
		subjects_count: 0,
		overall_average: 0
	});

	let distribution = $state<Distribution>({
		excellent: 0,
		good: 0,
		average: 0,
		support: 0
	});

	let subjectPerformance = $state<SubjectPerformance[]>([]);
	let topStudents = $state<StudentAnalytics[]>([]);
	let supportStudents = $state<StudentAnalytics[]>([]);

	// TODO: replace with real auth/session data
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
	let notificationsOpen = $state(false);

	const navItems = [
		{ href: '/dashboard', label: 'Dashboard', active: true },
		{ href: '/classes', label: 'My Classes' },
		{ href: '/students', label: 'Students' },
		{ href: '/grades', label: 'Grades' },
		{ href: '/analytics', label: 'Analytics' },
		{ href: '/reports', label: 'Reports' },
		{ href: '/settings', label: 'Settings' }
	];

	const quickActions = [
		{ label: 'View Students', href: '/students' },
		{ label: 'Add Grades', href: '/grades' },
		{ label: 'Generate Report', href: '/reports' }
	];

	const supportCount = $derived(distribution.support);

	function statusBadge(average: number) {
		if (average >= 16) return { label: 'Excellent', class: 'badge--excellent' };
		if (average >= 14) return { label: 'Good', class: 'badge--good' };
		if (average >= 10) return { label: 'Average', class: 'badge--average' };
		return { label: 'Needs support', class: 'badge--support' };
	}

	onMount(async () => {
		try {
			dashboard = await getDashboard();
			topStudents = await getTopStudents();
			supportStudents = await getSupportStudents();
			subjectPerformance = await getSubjectPerformance();
			distribution = await getDistribution();
		} catch (error) {
			console.error(error);
		} finally {
			loading = false;
		}
	});

	const distributionTotal = $derived(
		distribution.excellent + distribution.good + distribution.average + distribution.support || 1
	);

	const distributionRows = $derived([
		{ label: 'Excellent', value: distribution.excellent, color: 'bg-indigo-600' },
		{ label: 'Good', value: distribution.good, color: 'bg-blue-600' },
		{ label: 'Average', value: distribution.average, color: 'bg-amber-500' },
		{ label: 'Needs support', value: distribution.support, color: 'bg-red-500' }
	]);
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
				<h1 class="text-[15px] font-semibold text-slate-900">Welcome back, {teacher.name}</h1>
				<p class="text-[12.5px] text-slate-500">{today}</p>
			</div>

			<div class="flex items-center gap-4">
				<!-- Notifications -->
				<div class="relative">
					<button
						onclick={() => (notificationsOpen = !notificationsOpen)}
						class="relative flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 text-slate-500 hover:bg-slate-50"
						aria-label="Notifications"
					>
						<svg
							width="16"
							height="16"
							viewBox="0 0 24 24"
							fill="none"
							stroke="currentColor"
							stroke-width="2"
						>
							<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" />
							<path d="M13.73 21a2 2 0 0 1-3.46 0" />
						</svg>
						{#if supportCount > 0}
							<span
								class="absolute -right-0.5 -top-0.5 flex h-4 w-4 items-center justify-center rounded-full bg-red-500 text-[10px] font-semibold text-white"
							>
								{supportCount}
							</span>
						{/if}
					</button>

					{#if notificationsOpen}
						<div
							class="absolute right-0 z-10 mt-2 w-72 rounded-xl border border-slate-200 bg-white p-2 shadow-lg"
						>
							<p
								class="px-2 py-1.5 text-[12px] font-semibold uppercase tracking-wide text-slate-500"
							>
								Notifications
							</p>
							{#if supportCount > 0}
								<div class="rounded-lg px-2 py-2 text-[13px] text-slate-700 hover:bg-slate-50">
									{supportCount} student{supportCount > 1 ? 's' : ''} need extra support this week.
								</div>
							{:else}
								<div class="px-2 py-2 text-[13px] text-slate-500">You're all caught up.</div>
							{/if}
						</div>
					{/if}
				</div>

				<!-- Profile menu -->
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
			</div>
		</header>

		<!-- Content -->
		<main class="flex-1 overflow-y-auto px-8 py-7">
			{#if loading}
				<div class="flex items-center justify-center py-24 text-slate-500">
					<div
						class="mr-3 h-4 w-4 animate-spin rounded-full border-2 border-slate-200 border-t-blue-600"
					></div>
					<span class="text-[13.5px]">Loading dashboard…</span>
				</div>
			{:else}
				<!-- Stat cards -->
				<section class="grid grid-cols-2 gap-4 xl:grid-cols-4">
					<div class="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
						<p class="text-[13px] font-medium text-slate-500">Classes</p>
						<p class="mt-2 text-[26px] font-semibold leading-none text-slate-900">
							{dashboard.classrooms_count}
						</p>
					</div>
					<div class="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
						<p class="text-[13px] font-medium text-slate-500">Students</p>
						<p class="mt-2 text-[26px] font-semibold leading-none text-slate-900">
							{dashboard.students_count}
						</p>
					</div>
					<div class="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
						<p class="text-[13px] font-medium text-slate-500">Overall Average</p>
						<p class="mt-2 text-[26px] font-semibold leading-none text-slate-900">
							{dashboard.overall_average}<span class="text-[14px] font-medium text-slate-400"
								>/20</span
							>
						</p>
					</div>
					<div class="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
						<p class="text-[13px] font-medium text-slate-500">Needs Support</p>
						<p class="mt-2 text-[26px] font-semibold leading-none text-red-500">
							{distribution.support}
						</p>
					</div>
				</section>

				<!-- Quick actions -->
				<section class="mt-5 flex flex-wrap gap-3">
					{#each quickActions as action}
						<a
							href={action.href}
							class="rounded-lg border border-slate-200 bg-white px-4 py-2 text-[13.5px] font-medium text-slate-700 shadow-sm hover:border-slate-300 hover:bg-slate-50"
						>
							{action.label}
						</a>
					{/each}
				</section>

				<!-- Charts -->
				<section class="mt-6 grid grid-cols-1 gap-5 xl:grid-cols-2">
					<div class="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
						<h2 class="text-[14px] font-semibold text-slate-900">Subject Performance</h2>
						<p class="mt-0.5 text-[12.5px] text-slate-500">
							Average grade by subject across your classes
						</p>
						<div class="mt-4">
							<PerformanceChart
								labels={subjectPerformance.map((item) => item.subject)}
								values={subjectPerformance.map((item) => item.average)}
							/>
						</div>
					</div>

					<div class="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
						<h2 class="text-[14px] font-semibold text-slate-900">Performance Distribution</h2>
						<p class="mt-0.5 text-[12.5px] text-slate-500">
							How your students are distributed by level
						</p>

						<div class="mt-5 flex h-2 w-full overflow-hidden rounded-full bg-slate-100">
							{#each distributionRows as row}
								<span class={row.color} style="width: {(row.value / distributionTotal) * 100}%"
								></span>
							{/each}
						</div>

						<div class="mt-5 space-y-3">
							{#each distributionRows as row}
								<div class="flex items-center justify-between text-[13px]">
									<div class="flex items-center gap-2">
										<span class="h-2 w-2 rounded-full {row.color}"></span>
										<span class="text-slate-600">{row.label}</span>
									</div>
									<span class="font-medium text-slate-900">{row.value}</span>
								</div>
							{/each}
						</div>
					</div>
				</section>

				<!-- Tables -->
				<section class="mt-6 grid grid-cols-1 gap-5 xl:grid-cols-2">
					<div class="rounded-xl border border-slate-200 bg-white shadow-sm">
						<div class="border-b border-slate-200 px-6 py-4">
							<h2 class="text-[14px] font-semibold text-slate-900">Top Students</h2>
						</div>
						<div class="px-6 py-2">
							{#each topStudents as student, i}
								<div
									class="flex items-center justify-between py-3 {i < topStudents.length - 1
										? 'border-b border-slate-100'
										: ''}"
								>
									<div class="flex items-center gap-3">
										<span
											class="flex h-7 w-7 items-center justify-center rounded-full bg-blue-50 text-[12px] font-semibold text-blue-600"
										>
											{i + 1}
										</span>
										<span class="text-[13.5px] text-slate-700">{student.student}</span>
									</div>
									<span class="text-[13.5px] font-semibold text-emerald-500">{student.average}</span
									>
								</div>
							{/each}
							{#if topStudents.length === 0}
								<p class="py-6 text-center text-[13px] text-slate-400">No data yet.</p>
							{/if}
						</div>
					</div>

					<div class="rounded-xl border border-slate-200 bg-white shadow-sm">
						<div class="border-b border-slate-200 px-6 py-4">
							<h2 class="text-[14px] font-semibold text-slate-900">Students Requiring Support</h2>
						</div>
						<div class="px-6 py-2">
							{#each supportStudents as student, i}
								<div
									class="flex items-center justify-between py-3 {i < supportStudents.length - 1
										? 'border-b border-slate-100'
										: ''}"
								>
									<span class="text-[13.5px] text-slate-700">{student.student}</span>
									<span
										class="rounded-md px-2 py-0.5 text-[12px] font-semibold {statusBadge(
											student.average
										).class}"
									>
										{student.average}
									</span>
								</div>
							{/each}
							{#if supportStudents.length === 0}
								<p class="py-6 text-center text-[13px] text-slate-400">
									No students currently flagged.
								</p>
							{/if}
						</div>
					</div>
				</section>
			{/if}
		</main>
	</div>
</div>

<style>
	.badge--excellent {
		background-color: #eef2ff;
		color: #4f46e5;
	}
	.badge--good {
		background-color: #eff6ff;
		color: #2563eb;
	}
	.badge--average {
		background-color: #fffbeb;
		color: #b45309;
	}
	.badge--support {
		background-color: #fef2f2;
		color: #ef4444;
	}
</style>
