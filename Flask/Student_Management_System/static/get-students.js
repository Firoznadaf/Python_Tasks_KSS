
let students = [];
let editingStudentId = null;

// TOAST MESSAGE
function showToast(message, type = "success") {
    const toast = document.getElementById("toast");
    if (!toast) return;

    toast.textContent = message;
    toast.className = `toast show ${type}`;

    clearTimeout(toast._timer);

    toast._timer = setTimeout(() => {
        toast.className = "toast";
    }, 3500);
}

// ESCAPE HTML
function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// SPLIT NAME
function splitName(fullName) {
    const parts = String(fullName || "").trim().split(/\s+/);

    return {
        firstName: parts[0] || "",
        lastName: parts.slice(1).join(" ") || "—"
    };
}

// GET ALL STUDENTS
async function fetchStudents() {
    try {
        const response = await fetch(`${API_BASE}/`);

        if (!response.ok) {
            throw new Error("Failed to fetch students");
        }

        const data = await response.json();

        students = data.students || [];

        const count = document.getElementById("heroStudentCount");
        if (count) count.textContent = students.length;

        renderStudents();

    } catch (error) {
        console.error("Fetch error:", error);
        showToast("Cannot connect to FastAPI server", "error");
    }
}

// DISPLAY AND SEARCH STUDENTS
function renderStudents() {
    const searchInput = document.getElementById("searchInput");
    const tbody = document.getElementById("studentTableBody");
    const emptyState = document.getElementById("emptyState");

    if (!searchInput || !tbody) return;

    const query = searchInput.value.trim().toLowerCase();

    const filtered = students.filter(student =>
        String(student.id).toLowerCase().includes(query) ||
        String(student.name).toLowerCase().includes(query) ||
        String(student.course).toLowerCase().includes(query)
    );

    if (emptyState) {
        emptyState.style.display = filtered.length ? "none" : "block";
    }

    tbody.innerHTML = filtered.map(student => {
        const name = splitName(student.name);
        const id = Number(student.id);

        return `
            <tr>
                <td class="id-cell">#${escapeHtml(student.id)}</td>
                <td class="fw-600">${escapeHtml(name.firstName)}</td>
                <td>${escapeHtml(name.lastName)}</td>
                <td>${escapeHtml(student.age)}</td>
                <td>${escapeHtml(student.marks)}</td>
                <td>${escapeHtml(student.course)}</td>

                <td class="text-right">
                    <div class="action-icons">

                        <button type="button"
                            class="icon-btn edit"
                            onclick="openEditModal(${id})"
                            title="Edit student">
                            <img src="/public/icons/edit.svg" alt="Edit">
                        </button>

                        <button type="button"
                            class="icon-btn delete"
                            onclick="deleteStudent(${id})"
                            title="Delete student">
                            <img src="/public/icons/delete.svg" alt="Delete">
                        </button>

                    </div>
                </td>
            </tr>
        `;
    }).join("");
}

// GET STUDENT BY ID
async function getStudentById() {
    const input = document.getElementById("lookupIdInput");
    const id = input ? input.value.trim() : "";

    if (!id) {
        showToast("Enter a Student ID", "error");
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/${Number(id)}`);
        const data = await response.json();

        if (!response.ok) {
            showToast(data.detail || "Student not found", "error");
            return;
        }

        displayStudent(data.student);

    } catch (error) {
        console.error("Get student error:", error);
        showToast("Error fetching student data", "error");
    }
}

// DISPLAY STUDENT DETAILS
function displayStudent(student) {
    const container = document.getElementById("studentDetails");

    if (!container) {
        console.error("studentDetails element not found in HTML");
        return;
    }

    const name = splitName(student.name);

    container.innerHTML = `
        <div class="student-detail-card">
            <h3>Student Details</h3>

            <p><strong>First Name:</strong> ${escapeHtml(name.firstName)}</p>
            <p><strong>Last Name:</strong> ${escapeHtml(name.lastName)}</p>
            <p><strong>Student ID:</strong> ${escapeHtml(student.id)}</p>
            <p><strong>Course:</strong> ${escapeHtml(student.course)}</p>
            <p><strong>Age:</strong> ${escapeHtml(student.age)}</p>
            <p><strong>Marks:</strong> ${escapeHtml(student.marks)}</p>
        </div>
    `;

    container.scrollIntoView({
        behavior: "smooth",
        block: "nearest"
    });
}

// RESET SEARCH
function resetSearch() {
    const searchInput = document.getElementById("searchInput");
    const lookupInput = document.getElementById("lookupIdInput");
    const details = document.getElementById("studentDetails");

    if (searchInput) searchInput.value = "";
    if (lookupInput) lookupInput.value = "";
    if (details) details.innerHTML = "";

    renderStudents();

    showToast("Search reset successfully");
}

// OPEN EDIT MODAL
function openEditModal(id) {
    const student = students.find(
        item => Number(item.id) === Number(id)
    );

    if (!student) return;

    const name = splitName(student.name);

    editingStudentId = Number(id);

    document.getElementById("editId").value = student.id;
    document.getElementById("editFirstName").value = name.firstName;
    document.getElementById("editLastName").value =
        name.lastName === "—" ? "" : name.lastName;
    document.getElementById("editAge").value = student.age;
    document.getElementById("editMarks").value = student.marks;
    document.getElementById("editCourse").value = student.course;

    document.getElementById("editModal").classList.add("open");
}

// CLOSE EDIT MODAL
function closeEditModal() {
    editingStudentId = null;
    document.getElementById("editModal").classList.remove("open");
}

// UPDATE STUDENT
async function saveEdit(event) {
    event.preventDefault();

    if (editingStudentId === null) return;

    const firstName = document.getElementById("editFirstName").value.trim();
    const lastName = document.getElementById("editLastName").value.trim();

    const payload = {
        id: editingStudentId,
        name: `${firstName} ${lastName}`.trim(),
        age: Number(document.getElementById("editAge").value),
        marks: Number(document.getElementById("editMarks").value),
        course: document.getElementById("editCourse").value.trim()
    };

    try {
        const response = await fetch(`${API_BASE}/${editingStudentId}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            showToast(data.detail || "Unable to update student", "error");
            return;
        }

        closeEditModal();
        showToast(data.message || "Student updated successfully");

        await fetchStudents();

    } catch (error) {
        console.error("Update error:", error);
        showToast("Error updating student", "error");
    }
}

// DELETE STUDENT
async function deleteStudent(id) {
    if (!confirm(`Delete student #${id}?`)) return;

    try {
        const response = await fetch(`${API_BASE}/${id}`, {
            method: "DELETE"
        });

        const data = await response.json();

        if (!response.ok) {
            showToast(data.detail || "Unable to delete student", "error");
            return;
        }

        showToast(data.message || "Student deleted successfully");

        await fetchStudents();

    } catch (error) {
        console.error("Delete error:", error);
        showToast("Error deleting student", "error");
    }
}


