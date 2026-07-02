<script lang="ts">
	import { login as loginUser } from '$lib/api/auth';
	import { goto } from '$app/navigation';
	let email = $state('');
	let password = $state('');

	async function handleLogin() {
		try {
			const result = await loginUser(email, password);

			console.log(result);

			if (result.access_token) {
				localStorage.setItem('token', result.access_token);

				await goto('/dashboard');
			} else {
				console.error('Login failed', result);
			}
		} catch (error) {
			console.error(error);
		}
	}
</script>

<div class="min-h-screen flex">
	<!-- Left Section -->
	<div class="hidden lg:flex w-1/2 bg-blue-50 flex-col justify-center items-center px-12">
		<div class="max-w-md text-center">
			<div
				class="w-20 h-20 bg-blue-600 rounded-xl mx-auto flex items-center justify-center shadow-lg"
			>
				<span class="text-white text-3xl">✨</span>
			</div>

			<h1 class="mt-8 text-5xl font-bold text-blue-700">Empowering Educators with AI</h1>

			<p class="mt-6 text-slate-600 leading-relaxed">
				Simplify lesson planning, track student performance, and gain actionable educational
				insights with EduFlow.
			</p>

			<div class="grid grid-cols-2 gap-4 mt-10">
				<div class="bg-white rounded-xl p-4 shadow-sm border border-slate-200 text-left">
					<h3 class="font-semibold text-slate-800">Fast Planning</h3>

					<p class="text-sm text-slate-500 mt-2">Generate lesson plans in seconds.</p>
				</div>

				<div class="bg-white rounded-xl p-4 shadow-sm border border-slate-200 text-left">
					<h3 class="font-semibold text-slate-800">Smart Analytics</h3>

					<p class="text-sm text-slate-500 mt-2">Monitor student performance instantly.</p>
				</div>
			</div>

			<!-- Replace later with your own image -->
			<div
				class="mt-10 h-56 rounded-2xl bg-gradient-to-br from-cyan-300 to-teal-500 flex items-center justify-center"
			>
				<span class="text-white text-6xl">📚</span>
			</div>
		</div>
	</div>

	<!-- Right Section -->
	<div class="w-full lg:w-1/2 flex items-center justify-center px-12 bg-white">
		<div class="w-full max-w-lg">
			<div class="mb-10">
				<div class="flex items-center gap-3">
					<div class="w-10 h-10 rounded-lg bg-blue-600 flex items-center justify-center">
						<span class="text-white font-bold"> E </span>
					</div>

					<div>
						<h2 class="font-bold text-blue-700 text-xl">EduFlow</h2>

						<p class="text-sm text-slate-500">AI-Powered Educational Platform</p>
					</div>
				</div>
			</div>

			<h1 class="text-3xl font-bold text-slate-900">Welcome Back</h1>

			<p class="text-slate-500 mt-2">Sign in to access your educational workspace.</p>

			<form
				onsubmit={(e) => {
					e.preventDefault();
					handleLogin();
				}}
			>
				<div>
					<label for="email" class="block text-sm font-medium text-slate-700 mb-2"> Email </label>

					<input
						id="email"
						type="email"
						bind:value={email}
						placeholder="teacher@school.ma"
						class="w-full rounded-xl border border-slate-300 px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition"
					/>
				</div>

				<div>
					<label for="password" class="block text-sm font-medium text-slate-700 mb-2">
						Password
					</label>

					<input
						id="password"
						type="password"
						bind:value={password}
						placeholder="••••••••"
						class="w-full rounded-xl border border-slate-300 px-4 py-3 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition"
					/>
				</div>

				<button
					type="submit"
					class="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-xl font-semibold shadow-md transition duration-200"
				>
					Sign In
				</button>
			</form>

			<div class="mt-8 text-center text-sm text-slate-500">EduFlow © 2026</div>
		</div>
	</div>
</div>
