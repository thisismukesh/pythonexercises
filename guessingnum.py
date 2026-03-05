import random

secretnum = random.randint(0, 101)
guess = 0

while guess != secretnum:
 guess = int(input("Guess the number: "))
 if guess < secretnum:
   print("Too low")
 elif guess > secretnum:
   print("Too high")
 else:
   print("Correct!")