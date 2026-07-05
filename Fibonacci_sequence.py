def fib(n, prev1, prev2):
    if n == 0:
        return
    curr = prev1 + prev2
    print(curr, end=' ')
    fib(n - 1, prev2, curr)

def printFib(n):
    if n < 1:
        print("Invalid number of terms")
    elif n == 1:
        print(0)
    else:
        print(0, 1, end=' ')
        fib(n - 2, 0, 1)
        print()  # for newline after printing the series


n = int(input("How long fibonacci series you want to print : "))
printFib(n)
