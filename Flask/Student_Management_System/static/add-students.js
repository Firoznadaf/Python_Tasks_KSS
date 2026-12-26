const API_BASE = "http://127.0.0.1:8000/students";

async function addStudent(event) {
  event.preventDefault();

  const firstName = document.getElementById("addFirstName").value.trim();
  const lastName = document.getElementById("addLastName").value.trim();

  const payload = {
    id: Number(document.getElementById("addId").value),
    name: `${firstName} ${lastName}`.trim(),
    age: Number(document.getElementById("addAge").value),
    marks: Number(document.getElementById("addMarks").value),
    course: document.getElementById("addCourse").value.trim()
  };

  try {
    const response = await fetch(`${API_BASE}/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(payload)
    });

    const data = await response.json();

    if (!response.ok) {
      showToast(data.detail || "Unable to add student", "error");
      return;
    }

    document.getElementById("addStudentForm").reset();

    showToast(data.message || "Student added successfully");

    fetchStudents();
  } catch (error) {
    console.error(error);
    showToast("Error connecting to API server", "error");
  }
}
