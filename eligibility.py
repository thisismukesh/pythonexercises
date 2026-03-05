age = int(input("Enter your age: "))

if age < 0:
   print("Invalid age.")
elif age < 16:
   print("You are not eligible to drive or vote.")
elif age < 18:
   print("You are eligible to drive but not vote.")
elif age < 21:
   print("You can drive and vote, but not drink alcohol in the U.S.")
else:
   print("You can drive, vote, and legally drink alcohol in the U.S.")