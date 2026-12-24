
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

    if (id === "" || name === "" || author === "") {
        alert("Please enter all book details!");
        return;
    }

    let duplicate = books.some(book =>
        String(book.id).toLowerCase() === id.toLowerCase()
    );

    if (duplicate) {
        alert("Book ID already exists!");
        return;
    }

    books.push({
        id: id,
        name: name,
        author: author,
        status: "Available"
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

    if (!table) return;

    table.innerHTML = "";

    let searchValue = document.getElementById("search").value.toLowerCase();

    let filteredBooks = books.filter(book =>
        String(book.id).toLowerCase().includes(searchValue) ||
        String(book.name).toLowerCase().includes(searchValue) ||
        String(book.author).toLowerCase().includes(searchValue)
    );

    if (filteredBooks.length === 0) {
        let row = table.insertRow();
        let cell = row.insertCell();

        cell.colSpan = 5;
        cell.textContent = "No books found.";
    }

    filteredBooks.forEach(book => {
        let row = table.insertRow();

        row.insertCell().textContent = book.id;
        row.insertCell().textContent = book.name;
        row.insertCell().textContent = book.author;

        let statusCell = row.insertCell();
        let statusSpan = document.createElement("span");

        statusSpan.textContent = book.status;
        statusSpan.className =
            book.status === "Available"
                ? "available-status"
                : "issued-status";

        statusCell.appendChild(statusSpan);

        let actionCell = row.insertCell();

        let editButton = document.createElement("button");
        editButton.textContent = "Edit";
        editButton.className = "edit-btn";
        editButton.onclick = function () {
            editBook(book.id);
        };

        let deleteButton = document.createElement("button");
        deleteButton.textContent = "Delete";
        deleteButton.className = "delete-btn";
        deleteButton.onclick = function () {
            deleteBook(book.id);
        };

        let statusButton = document.createElement("button");
        statusButton.textContent =
            book.status === "Available" ? "Issue" : "Return";
        statusButton.className = "status-btn";
        statusButton.onclick = function () {
            toggleBookStatus(book.id);
        };

        actionCell.appendChild(editButton);
        actionCell.appendChild(deleteButton);
        actionCell.appendChild(statusButton);
    });

    updateDashboard();
}

// Search Book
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

    book.status =
        book.status === "Available" ? "Issued" : "Available";

    saveBooks();
    displayBooks();
}

// Update Dashboard
function updateDashboard() {
    let total = books.length;

    let available = books.filter(
        book => book.status === "Available"
    ).length;

    let issued = books.filter(
        book => book.status === "Issued"
    ).length;

    document.getElementById("totalBooks").textContent = total;
    document.getElementById("availableBooks").textContent = available;
    document.getElementById("issuedBooks").textContent = issued;

    document.getElementById("totalBooksBottom").textContent = total;
    document.getElementById("availableBooksBottom").textContent = available;
    document.getElementById("issuedBooksBottom").textContent = issued;
}

// Load books when page opens
displayBooks();
