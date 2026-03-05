secret_password = "123"
attempts = 0

for i in range(1000):
   guess = str(i).zfill(3)
   attempts += 1
  
   print("Trying:", guess)
  
   if guess == secret_password:
       print("Password found:", guess)
       print("Attempts:", attempts)
       break