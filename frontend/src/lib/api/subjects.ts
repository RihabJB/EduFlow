const API_URL = 'http://localhost:8000';

export async function getSubjectPerformance() {

    const response = await fetch(
        `${API_URL}/subjects/performance`
    );

    return await response.json();
}