<script lang="ts">
	import { onMount } from 'svelte';
	import { page } from '$app/state';

	import { getStudent, getStudentGrades, getStudentAverage } from '$lib/api/students';

	import { getStudentSubjectPerformance } from '$lib/api/students';

	type SubjectPerformance = {
		subject: string;
		average: number;
	};

	let subjectPerformance = $state<SubjectPerformance[]>([]);
	const id = page.params.id ?? '';

	let student = $state<any>(null);

	let grades = $state<any[]>([]);

	let average = $state(0);

	onMount(async () => {
		try {
			student = await getStudent(id);

			const gradesResponse = await getStudentGrades(id);

			grades = gradesResponse.grades;

			const averageResponse = await getStudentAverage(id);

			average = averageResponse.average;

			subjectPerformance = await getStudentSubjectPerformance(id);
		} catch (error) {
			console.error(error);
		}
	});
</script>

<div class="min-h-screen bg-slate-50 p-8">
	{#if student}
		<div class="bg-white rounded-xl shadow p-8">
			<h1 class="text-4xl font-bold">
				{student.first_name}
				{student.last_name}
			</h1>

			<p class="text-slate-500 mt-2">Student Profile</p>

			<div class="grid md:grid-cols-3 gap-6 mt-8">
				<div class="bg-blue-50 rounded-xl p-6">
					<p>Average</p>

					<h2 class="text-3xl font-bold text-blue-700">
						{average}
					</h2>
				</div>

				<div class="bg-green-50 rounded-xl p-6">
					<p>Classroom</p>

					<h2 class="text-2xl font-bold text-green-700">
						{student.classroom_id}
					</h2>
				</div>

				<div class="bg-amber-50 rounded-xl p-6">
					<p>Status</p>

					<h2 class="text-2xl font-bold">
						{#if average >= 16}
							Excellent
						{:else if average >= 14}
							Good
						{:else if average >= 10}
							Average
						{:else}
							Needs Support
						{/if}
					</h2>
				</div>
			</div>
		</div>

		<div class="bg-white rounded-xl shadow mt-8 p-6">
			<h2 class="text-2xl font-semibold mb-4">Grades</h2>

			<table class="w-full">
				<thead>
					<tr>
						<th class="text-left"> Subject </th>

						<th class="text-left"> Evaluation </th>

						<th class="text-left"> Semester </th>

						<th class="text-left"> Grade </th>
					</tr>
				</thead>

				<tbody>
					{#each grades as grade}
						<tr class="border-t">
							<td>
								{grade.subject_id}
							</td>

							<td>
								{grade.evaluation_name}
							</td>

							<td>
								{grade.semester}
							</td>

							<td>
								{grade.value}
							</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
		<div class="bg-white rounded-xl shadow mt-8 p-6">
			<h2 class="text-2xl font-semibold mb-4">Subject Performance</h2>

			{#each subjectPerformance as item}
				<div class="flex justify-between py-3 border-b border-slate-100">
					<span>
						{item.subject}
					</span>

					<span class="font-semibold">
						{item.average}
					</span>
				</div>
			{/each}
		</div>
	{/if}
</div>
