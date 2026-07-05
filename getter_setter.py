class Student:
    def __init__(self, name):
        self._name = name 

    # Getter method
    @property
    def name(self):
        return self._name

    # Setter method
    @name.setter
    def name(self, new_name):
        if len(new_name) >= 2:
            self._name = new_name
        else:
            print("Name is too short!")


s = Student("Utsab")
print(s.name)      # Calls the getter

s.name = "Roy"     # Calls the setter
print(s.name)

s.name = "A"       # Invalid, setter will print warning
