from book_operations import get_all_books

print("Library Management System")
books = get_all_books()
for book in books:
    print(book)