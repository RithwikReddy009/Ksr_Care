from bcrypt import gensalt,hashpw,checkpw


def verifiypassword(current_pass,hashedPassword):
    confirm=checkpw(current_pass.encode("UTF-8"),hashedPassword.encode("UTF-8"))
    if confirm:
        return True
    else:
       return False

def generate_hashedpassword(plainpass:str):
    hashwedpw=hashpw(plainpass.encode(),gensalt())
    return hashwedpw.decode("UTF-8")



