password = input("Create a password: ")
has_digit = False
has_specialchar = False
specialchars = "!@#$%^&*()_+=-"
if len(password) < 8:
 print("Password should be at least 8 characters long")
else:
 for char in password:
   if char.isdigit():
     has_digit = True
   if char in specialchars:
     has_specialchar = True
  
 if (not has_digit) or (not has_specialchar):
   print("Password must contain at least 1 digit and 1 special character")
 else:
   print("Password successfully created")