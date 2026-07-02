<script lang="ts">
	import { onMount } from 'svelte';

	import { getStudents } from '$lib/api/students';

	type Student = {
		id: number;
		first_name: string;
		last_name: string;
		classroom_id: number;
	};

	let students = $state<Student[]>([]);

	onMount(async () => {
		students = await getStudents();
	});
</script>

<div class="min-h-screen bg-slate-50 p-8">
	<h1 class="text-4xl font-bold text-slate-900">Students</h1>

	<p class="text-slate-500 mt-2">Manage and track student performance.</p>

	<div class="bg-white rounded-xl shadow mt-8 overflow-hidden">
		<table class="w-full">
			<thead class="bg-slate-100">
				<tr>
					<th class="text-left p-4"> ID </th>

					<th class="text-left p-4"> First Name </th>

					<th class="text-left p-4"> Last Name </th>

					<th class="text-left p-4"> Class </th>

					<th class="text-left p-4"> Actions </th>
				</tr>
			</thead>

			<tbody>
				{#each students as student}
					<tr class="border-t">
						<td class="p-4">
							{student.id}
						</td>

						<td class="p-4">
							{student.first_name}
						</td>

						<td class="p-4">
							{student.last_name}
						</td>

						<td class="p-4">
							{student.classroom_id}
						</td>

						<td class="p-4">
							<a href={`/students/${student.id}`} class="text-blue-600"> View Profile </a>
						</td>
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
</div>
