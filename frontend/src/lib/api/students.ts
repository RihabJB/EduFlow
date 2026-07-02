const API_URL = 'http://localhost:8000';

function authHeader() {
    return {
        Authorization: `Bearer ${localStorage.getItem("token")}`
    };
}

export async function getStudent(id: number) {

    const response = await fetch(
        `${API_URL}/teacher/students/${id}`,
        {
            headers: authHeader()
        }
    );

    return await response.json();
}