quiz = [
    {
        "question": "What is the capital of France?",
        "options": ["Berlin", "Madrid", "Paris", "Rome"],
        "correct": 3
    },
    {
        "question": "Which planet is known as the Red Planet?",
        "options": ["Earth", "Mars", "Jupiter", "Saturn"],
        "correct": 2
    },
    {
        "question": "Who wrote 'Hamlet'?",
        "options": ["Charles Dickens", "William Shakespeare", "Jane Austen", "Leo Tolstoy"],
        "correct": 2
    },
    {
        "question": "What is the largest ocean on Earth?",
        "options": ["Indian Ocean", "Arctic Ocean", "Atlantic Ocean", "Pacific Ocean"],
        "correct": 4
    },
    {
        "question": "What is the square root of 64?",
        "options": ["6", "8", "10", "12"],
        "correct": 2
    },
    {
        "question": "Which gas do plants absorb from the atmosphere?",
        "options": ["Oxygen", "Hydrogen", "Nitrogen", "Carbon Dioxide"],
        "correct": 4
    },
    {
        "question": "In which continent is the Sahara Desert located?",
        "options": ["Asia", "Africa", "Australia", "South America"],
        "correct": 2
    },
     {
        "question": "What is the chemical symbol for water?",
        "options": ["H2O", "O2", "CO2", "NaCl"],
        "correct": 1
    },
    {
        "question": "Who is known as the father of computers?",
        "options": ["Alan Turing", "Charles Babbage", "Bill Gates", "Steve Jobs"],
        "correct": 2
    }
]

levels = [1000, 2000, 5000, 10000, 20000, 30000, 50000, 75000, 100000]
money = 0

for i in range(0, len(quiz)):
    print(f"------------------- Question for Rs.{levels[i]} -------------------") 
    print(quiz[i]["question"])
    print(f"a. {quiz[i]['options'][0]}                 b. {quiz[i]['options'][1]}")
    print(f"c. {quiz[i]['options'][2]}                 d. {quiz[i]['options'][3]}")
    userAns = int(input("\nEnter the answer (1-4) : "))
    
    if(quiz[i]['correct'] == userAns):
        print(f"Correct ans, You won Rs.{levels[i]} 😍\n\n")
        
        if(i == 3):
            money = 10000
        elif(i == 6):
            money = 50000
        elif(i == 8):
            money = 100000
            
    else:
        print("Wrong Ans 😒")
        break
        
print(f"\n\nYou final amount is Rs.{money} ❤")
            