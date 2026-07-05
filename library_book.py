class Library:
    no_of_book = 0
    book_list = []
    def addBook(self, *book_names):
        for book in book_names:
            self.book_list.append(book)
            self.no_of_book += 1
    
    def showBookList(self):
        print(f"No of book : {self.no_of_book}")
        print(f"Book List : {self.book_list}")
        
    def checkBookList(self):
        if(self.no_of_book == len(self.book_list)):
            print('Everything is fine 😉')
        else:
            print('Count is mis-match 😢')
            
        
temp = Library()
temp.addBook('Let Us C', 'Effective C++', 'Head First Java', 'python basics', 'AI for Kids')
temp.showBookList()
temp.checkBookList()