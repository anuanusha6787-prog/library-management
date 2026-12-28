
let books = JSON.parse(localStorage.getItem("books")) || [];

// Save books
function saveBooks() {
    localStorage.setItem("books", JSON.stringify(books));
}

// Add Book
function addBook() {
    let id = document.getElementById("bookId").value.trim();
    let name = document.getElementById("bookName").value.trim();
    let author = document.getElementById("author").value.trim();

    if (!id || !name || !author) {
        alert("Please enter all book details!");
        return;
    }

    if (books.some(book =>
        String(book.id).toLowerCase() === id.toLowerCase()
    )) {
        alert("Book ID already exists!");
        return;
    }

    books.push({
        id,
        name,
        author,
        status: "Available",
        studentId: "",
        studentName: "",
        department: "",
        issueDate: "",
        returnDate: ""
    });

    saveBooks();
    displayBooks();

    document.getElementById("bookId").value = "";
    document.getElementById("bookName").value = "";
    document.getElementById("author").value = "";

    alert("Book added successfully!");
}

// Display Books
function displayBooks() {
    let table = document.getElementById("bookTable");
    let search = document.getElementById("search").value.toLowerCase();

    table.innerHTML = "";

    let filteredBooks = books.filter(book =>
        String(book.id).toLowerCase().includes(search) ||
        String(book.name).toLowerCase().includes(search) ||
        String(book.author).toLowerCase().includes(search) ||
        String(book.studentName || "").toLowerCase().includes(search) ||
        String(book.studentId || "").toLowerCase().includes(search)
    );

    if (filteredBooks.length === 0) {
        let row = table.insertRow();
        let cell = row.insertCell();
        cell.colSpan = 10;
        cell.textContent = "No books found.";
    }

    filteredBooks.forEach(book => {
        let row = table.insertRow();

        [
            book.id,
            book.name,
            book.author,
            book.status,
            book.studentId || "-",
            book.studentName || "-",
            book.department || "-",
            book.issueDate || "-",
            book.returnDate || "-"
        ].forEach(value => {
            row.insertCell().textContent = value;
        });

        let actionCell = row.insertCell();

        let editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.className = "edit-btn";
        editButton.onclick = () => editBook(book.id);

        let deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.className = "delete-btn";
        deleteButton.onclick = () => deleteBook(book.id);

        let statusButton = document.createElement("button");
        statusButton.textContent =
            book.status === "Available" ? "Issue" : "Return";
        statusButton.className = "status-btn";
        statusButton.onclick = () => toggleBookStatus(book.id);

        actionCell.appendChild(editButton);
        actionCell.appendChild(deleteButton);
        actionCell.appendChild(statusButton);
    });

    updateDashboard();
}

// Search Books
function searchBook() {
    displayBooks();
}

// Edit Book
function editBook(id) {
    let book = books.find(book => book.id === id);
    if (!book) return;

    let newName = prompt("Enter new book name:", book.name);
    if (newName === null || newName.trim() === "") return;

    let newAuthor = prompt("Enter new author name:", book.author);
    if (newAuthor === null || newAuthor.trim() === "") return;

    book.name = newName.trim();
    book.author = newAuthor.trim();

    saveBooks();
    displayBooks();

    alert("Book updated successfully!");
}

// Delete Book
function deleteBook(id) {
    if (!confirm("Are you sure you want to delete this book?")) {
        return;
    }

    books = books.filter(book => book.id !== id);

    saveBooks();
    displayBooks();

    alert("Book deleted successfully!");
}

// Issue or Return Book
function toggleBookStatus(id) {
    let book = books.find(book => book.id === id);
    if (!book) return;

    if (book.status === "Available") {

        let studentId = prompt("Enter Student ID / Roll Number:");
        if (!studentId || !studentId.trim()) return;

        let studentName = prompt("Enter Student Name:");
        if (!studentName || !studentName.trim()) return;

        let department = prompt("Enter Class / Department:");
        if (!department || !department.trim()) return;

        let issueDate = prompt(
            "Enter Issue Date (YYYY-MM-DD):",
            new Date().toISOString().slice(0, 10)
        );
        if (!issueDate || !issueDate.trim()) return;

        let returnDate = prompt("Enter Expected Return Date (YYYY-MM-DD):");
        if (!returnDate || !returnDate.trim()) return;

        book.studentId = studentId.trim();
        book.studentName = studentName.trim();
        book.department = department.trim();
        book.issueDate = issueDate.trim();
        book.returnDate = returnDate.trim();
        book.status = "Issued";

        alert("Book issued successfully!");

    } else {
        if (!confirm("Return this book?")) return;

        book.status = "Available";

        // Keep the previous student details as a record.
        alert("Book returned successfully!");
    }

    saveBooks();
    displayBooks();
}

// Dashboard
function updateDashboard() {
    let total = books.length;

    let available = books.filter(
        book => book.status === "Available"
    ).length;

    let issued = books.filter(
        book => book.status === "Issued"
    ).length;

    const values = {
        totalBooks: total,
        availableBooks: available,
        issuedBooks: issued,
        totalBooksBottom: total,
        availableBooksBottom: available,
        issuedBooksBottom: issued
    };

    for (let id in values) {
        let element = document.getElementById(id);
        if (element) {
            element.textContent = values[id];
        }
    }
}

// Load Books
displayBooks();

// ADD STUDENT
let students = JSON.parse(localStorage.getItem("students")) || [];

function addStudent() {
    let studentId = document.getElementById("studentId").value.trim();
    let studentName = document.getElementById("studentName").value.trim();
    let department = document.getElementById("department").value.trim();
    let phone = document.getElementById("phone").value.trim();

    if (!studentId || !studentName || !department || !phone) {
        alert("Please fill all student details!");
        return;
    }

    if (students.some(student => student.id === studentId)) {
        alert("Student ID already exists!");
        return;
    }

    students.push({
        id: studentId,
        name: studentName,
        department: department,
        phone: phone
    });

    localStorage.setItem("students", JSON.stringify(students));

    displayStudents();

    document.getElementById("studentId").value = "";
    document.getElementById("studentName").value = "";
    document.getElementById("department").value = "";
    document.getElementById("phone").value = "";

    alert("Student added successfully!");
}

// DISPLAY STUDENTS
function displayStudents() {
    let table = document.getElementById("studentTable");

    if (!table) return;

    table.innerHTML = "";

    students.forEach((student, index) => {
        let row = table.insertRow();

        row.innerHTML = `
            <td>${student.id}</td>
            <td>${student.name}</td>
            <td>${student.department}</td>
            <td>${student.phone}</td>
            <td>
                <button onclick="editStudent(${index})">Edit</button>
                <button onclick="deleteStudent(${index})">Delete</button>
            </td>
        `;
    });
}

// EDIT STUDENT
function editStudent(index) {
    let student = students[index];

    let name = prompt("Enter Student Name:", student.name);
    if (name === null) return;

    let department = prompt("Enter Department:", student.department);
    if (department === null) return;

    let phone = prompt("Enter Phone Number:", student.phone);
    if (phone === null) return;

    if (!name.trim() || !department.trim() || !phone.trim()) {
        alert("Details cannot be empty!");
        return;
    }

    student.name = name.trim();
    student.department = department.trim();
    student.phone = phone.trim();

    localStorage.setItem("students", JSON.stringify(students));
    displayStudents();
}

// DELETE STUDENT
function deleteStudent(index) {
    if (confirm("Are you sure you want to delete this student?")) {
        students.splice(index, 1);
        localStorage.setItem("students", JSON.stringify(students));
        displayStudents();
    }
}

// LOAD STUDENTS
displayStudents();


