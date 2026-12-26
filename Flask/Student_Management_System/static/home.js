
function showHome() {
  document.getElementById("homePage").hidden = false;
  document.getElementById("addStudentPage").hidden = true;
  document.getElementById("getStudentsPage").hidden = true;
}

function showAddStudent() {
  document.getElementById("homePage").hidden = true;
  document.getElementById("addStudentPage").hidden = false;
  document.getElementById("getStudentsPage").hidden = true;
}

function showGetStudents() {
  document.getElementById("homePage").hidden = true;
  document.getElementById("addStudentPage").hidden = true;
  document.getElementById("getStudentsPage").hidden = false;

  fetchStudents();
}
