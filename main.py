import random

player_point = 0
pc_point = 0

def score(player_input, pc_input):
    global player_point, pc_point
    if player_input == "Cooperate" and pc_input == "Cooperate":
        pc_point += 3
        player_point += 3
    elif player_input == "Defect" and pc_input == "Cooperate":
        player_point += 5
    elif player_input == "Cooperate" and pc_input == "Defect":
        pc_point += 5
    else: 
        pc_point += 1
        player_point += 1

def game_theory():
    global player_point, pc_point
    while True:
        player_input = input("Cooperate or Defect? (Type 'exit' to quit): ").capitalize()
        if player_input == "Exit":
            print(f"Final Score: Player: {player_point}, PC: {pc_point}")
            break
        elif player_input not in ["Cooperate", "Defect"]:
            print("Invalid input. Please type 'Cooperate' or 'Defect'.")
            continue

        pc_input = random.choice(["Cooperate", "Defect"])

        score(player_input, pc_input)
        print(f"PC chose: {pc_input}")
        print(f"Round Score: Player: {player_point}, PC: {pc_point}")

game_theory()
