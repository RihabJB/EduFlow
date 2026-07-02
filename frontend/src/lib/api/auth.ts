const API_URL = 'http://localhost:8000';

export async function login(
    email: string,
    password: string
) {
    console.log({
        email,
        password
    });
    const payload = {
        email,
        password
    };

    console.log(JSON.stringify(payload));
    const response = await fetch(
        `${API_URL}/auth/login`,
        {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                email,
                password
            })
        }
    );

    return await response.json();
}