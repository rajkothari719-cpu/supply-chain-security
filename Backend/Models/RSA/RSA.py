#--------------------------------------------------------------- 
# Unit 3-Rivest Shamir Adlemen(RSA) Encryption 
#---------------------------------------------------------------

#Greatest Common Divisor 
def gcd(a,b): 
    while b!=0: 
        a,b=b,a%b 
    return a  
#Function to x,y along with the gcd such that a(x)+b(y)=gcd(a,b)
def extended_gcd(a,b): 
    if(b==0): 
        return a,1,0 
    gcdv,x1,y1=extended_gcd(b,a%b) 
    x=y1 
    y=x1-(a//b)*y1 
    return gcdv,x,y 
#Function to find modular inverse 
def modular_inverse(a,phi): 
    gcdv,x,y=extended_gcd(a,phi) 
    if(gcdv!=1): 
        print("Greatest Common Divisor needs to be 1") 
        return None 
    return x%phi  
#Function to generate private and public keys 
def gen_keys(p,q): #p and q are two prime numbers 
    n=p*q 
    phi=(p-1)*(q-1) 
    e=17#e is chosen as 17 as it commonly generates a gcd of 1 with the other number 
    d=modular_inverse(e,phi) 
    public_key=(e,n) 
    private_key=(d,n) 
    return public_key,private_key 
#Function to encrypt the message 
def encrypt(message, public_key): 
    e,n = public_key 
    ciphertext=pow(message,e,n) 
    return ciphertext
#Function to decrypt to encrypted message 
def decrypt(ciphertext,private_key):
    d,n=private_key 
    message=pow(ciphertext,d,n) 
    return message 
#Function to convert the text to number 
def text_to_number(text): 
    numbers=[] 
    for character in text: 
        numbers.append(ord(character))
    return numbers 
#Function to convert the number back to text 
def number_to_text(numbers): 
    text="" 
    for num in numbers: 
        text=text+chr(num) 
    return text 
#Function to encrypt the entire text 
def encrypt_text(public_key,text): 
    ciphertext=[] 
    num=text_to_number(text) 
    for n in num: 
        c=encrypt(n,public_key) 
        ciphertext.append(c) 
    return ciphertext 
#Function to decrypt the entire text 
def decrypt_text(private_key,ciphertext): 
    deciphertext=[] 
    for c in ciphertext: 
        d=decrypt(c,private_key) 
        deciphertext.append(d) 
    text=number_to_text(deciphertext) 
    return text  
if __name__ == "__main__":
    text="I love football"  
    public_key,private_key=gen_keys(213,11)
    print(encrypt_text(public_key,text)) 
    cipher=encrypt_text(public_key,text)
    print(decrypt_text(private_key,cipher))