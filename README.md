# iitm-project
testing environment details:-
-> operating system: arch linux x86_64
-> python version: Python 3.14.10
-> browser: mozilla firefox 161 linux build
-> kernel: 7.3.7-2-linux-zen
-> cpu: i7 12650H 
-> external dependencies/pip packages: nil
-> ram: 32 gb ddr4 2400 mhz
-> network inteface: default, localhost port 8000
-> communication protocol: http/1.1
-> text editor used: neovim

methods used:-
1. firstly, we need hmac verification. the attacker can just edit the message completely changes the output.
-> primarily, a post request is used here. the car can move in any direction if done so
-> a hmac is tamper proof. you cannot reverse engineer it.

2. using a secret key along with the hmac.
-> a normal fingerprint can be made by anyone, and also someone with malicious intent.
-> so our fix is using a secret key that only i (the server) knows.

3. a 256-bit authentication tag
-> now a question comes to mind: cant the attacker just guess the 256 bit hmac "seal?"
-> the answer is: absolutely not. a 256 bit key has 2^256 possibilities, and even post quantum has 2^128 possibilities.
-> it would take billions of years to reverse engineer, even with trillions or quadrillions of operations per second.

4. authentication always comes before decryption.
-> sure, our message may be encrypted but an attacker can simply just flip a few bits. this is termed as bit flipping.
-> so, my solution checks if the seal is valid and only decrypts if it is so.

5. copying a request
-> an attacker may literally just copy the post request putting out an identical output
-> hence, my solution entirely prevents that by sequencing the requests. if it doesnt match = discard.

6. timing
-> this happened to the TENEX series of operating systems during the 1970s.
-> a maintenance feature was used, that turned off timing.

7. authentication
-> a signed key is generated from the password a user inputs
-> only a valid password can make valid keys.
-> we used a random 128 bit salt and 200000 iterations.

8. duplicate requesting
-> an attacker may send a request twice in a very short time frame
-> this can also be done by double clicking

9. authorization
-> the student account may only do specific basic actions.
