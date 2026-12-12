# iitm-project

a python http server that accepts car-control commands over post requests, secured with hmac authentication, replay protection, and role-based authorization.

---

## testing environment

| component | details |
|---|---|
| operating system | arch linux x86_64 |
| kernel | 7.3.7-2-linux-zen |
| python version | python 3.14.10 |
| browser | mozilla firefox 161 (linux build) |
| cpu | intel i7-12650h |
| ram | 32 gb ddr4 2400 mhz |
| network interface | default, localhost port 8000 |
| communication protocol | http/1.1 |
| text editor | neovim |
| external dependencies / pip packages | none |

---

## security methods

### 1. hmac verification
- without verification, an attacker can edit the message completely and change the output.
- a post request is used here, so a tampered request could make the car move in any direction.
- an hmac is tamper-proof: it cannot be reversed to recover the key or forge a valid tag.

---

### 2. secret key with the hmac
- a plain fingerprint (hash) can be created by anyone, including someone with malicious intent.
- **fix:** use a secret key that only the server knows.

---

### 3. 256-bit authentication tag
- **question:** can't the attacker just guess the 256-bit hmac "seal"?
- **answer:** absolutely not. a 256-bit tag has 2^256 possibilities, and even against quantum attacks the effective security is still about 2^128.
- it would take billions of years to brute-force, even at trillions or quadrillions of operations per second.

---

### 4. authenticate before decrypting
- even if the message is encrypted, an attacker can flip a few bits (a **bit-flipping attack**).
- **solution:** check that the seal is valid first, and decrypt only if it is.

---

### 5. replay protection (copied requests)
- an attacker can copy a valid post request and replay it to produce an identical output.
- **solution:** requests are sequenced. if the sequence number doesn't match, the request is discarded.

---

### 6. timing attacks
- this happened to the **tenex** operating systems in the 1970s.
- a maintenance feature turned off timing protections, and the resulting side channel leaked information about the password check.
- **mitigation:** compare secrets in constant time (e.g. `hmac.compare_digest()`).

---

### 7. authentication (password-based key derivation)
- a signed key is derived from the password the user enters.
- only a valid password can produce valid keys.
- uses a **random 128-bit salt** and **200,000 iterations**.

---

### 8. duplicate requests
- an attacker may send a request twice within a very short time frame.
- this can also happen by accident, for example by double-clicking.

---

### 9. authorization
- the student account may only perform specific, basic actions.

---

## running

```bash

```
