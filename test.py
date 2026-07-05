import os

def find_winner(bidder_data):
    max_bid = 0
    winner = ''

    for key in bidder_data:
        if max_bid < bidder_data[key]:
            max_bid = bidder_data[key]
            winner = key

    print(f"The winner is {winner} with bid amount {max_bid}")


bidder_data = {}
flag = 'yes'

while flag == 'yes':
    name = input("What is your name: ")
    bid_price = int(input("What is your bid price: "))
    bidder_data[name] = bid_price

    flag = input("Are there any other bidders? Type 'yes' or 'no': ").lower()

    if flag == 'no':
        find_winner(bidder_data)
    elif flag == 'yes':
        # Cross-platform clear screen
        os.system('cls' if os.name == 'nt' else 'clear')