
const API = "http://127.0.0.1:8000/api/";

export async function getStudents() {
    const response = await fetch(`${API}students/`);

    const contentType = response.headers.get("content-type");

    if (!response.ok) {
        throw new Error(`Backend HTTP Error: ${response.status}`);
    }

    if (!contentType?.includes("application/json")) {
        throw new Error("Backend did not return JSON");
    }

    return await response.json();
}
