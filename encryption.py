import random
import string


str = input("Enter words to encode : ")
words = str.split()

def random_char(y):
       return ''.join(random.choice(string.ascii_letters) for x in range(y))

encodedStr = ''

# Loop through the words
for word in words:
    print(word)
    # print(type(len(word)))
    if len(word) <= 3:
        reversed_word = word[::-1]
        encodedStr = encodedStr + reversed_word + ' '
    else:
        rotated_word = word[1:] + word[0]
        encodedStr = encodedStr + random_char(3) + rotated_word + random_char(3) + ' '
        
print (encodedStr)