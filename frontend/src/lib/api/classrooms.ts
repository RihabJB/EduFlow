const API_URL = 'http://localhost:8000';

function authHeader() {
    return {
        Authorization: `Bearer ${localStorage.getItem("token")}`
    };
}

export async function getTeacherClasses() {

    const response = await fetch(
        `${API_URL}/teacher/classes`,
        {
            headers: authHeader()
        }
    );

    return await response.json();
}

export async function getClassDashboard(id: number) {

    const response = await fetch(
        `${API_URL}/teacher/classes/${id}`,
        {
            headers: authHeader()
        }
    );

    return await response.json();
}