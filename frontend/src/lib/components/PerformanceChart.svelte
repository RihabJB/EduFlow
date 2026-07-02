<script lang="ts">
	import { onMount } from 'svelte';
	import Chart from 'chart.js/auto';

	let canvas: HTMLCanvasElement;

	type Props = {
		labels: string[];
		values: number[];
	};

	const { labels, values }: Props = $props();

	onMount(() => {
		new Chart(canvas, {
			type: 'bar',

			data: {
				labels,

				datasets: [
					{
						label: 'Average Grade',
						data: values
					}
				]
			},

			options: {
				responsive: true,

				maintainAspectRatio: false
			}
		});
	});
</script>

<div class="h-80">
	<canvas bind:this={canvas}></canvas>
</div>
