const API_URL = 'http://localhost:8000';

export async function getDashboard() {

    const token = localStorage.getItem("token");

    const response = await fetch(
        `${API_URL}/teacher/dashboard`,
        {
            headers: {
                Authorization: `Bearer ${token}`
            }
        }
    );

    return await response.json();
}