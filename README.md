# iitm-project

readme of the project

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

## request formats for all scenarios

all of these requests are executable by the attacker interface on the web server at `localhost:8000`

### browser requests shared by all scenarios

```http
POST /scenario/select HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"id": "direct"}
```


```http
GET /scenario/state HTTP/1.1
Host: localhost:8000
```

```http
GET /car/state HTTP/1.1
Host: localhost:8000
```


```http
POST /scenario/reset HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{}
```

### 0. client and car


**browser -> simulator**

```http
POST /client/press HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"command": "F", "user": "driver", "password": ""}
```

**simulated client -> car**

```http
POST /car/command HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-User: driver

{"command": "F"}
```

**browser GET** · 

```http
GET /history HTTP/1.1
Host: localhost:8000
```

### 1. plain HTTP

**browser -> simulator**

```http
POST /client/press HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"command": "F", "user": "driver", "password": ""}
```

**simulated client -> car**

```http
POST /car/command HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-User: driver

{"command": "F"}
```

**browser GET** · Inspect the queue when interception is enabled.

```http
GET /intercept/state HTTP/1.1
Host: localhost:8000
```

### 2. hash

Scenario ID `hash`. The digest covers the exact body below, including the space after the colon.

**browser -> simulator**

```http
POST /client/press HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"command": "F", "user": "driver", "password": ""}
```

**simulated client -> car**

```http
POST /car/command HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-User: driver
X-Digest-Alg: sha256
X-Digest: 53d841b6ca1ba955d4a65c0eb6226527f6d15c98d5b6b9f7d55152e6eb4d8630

{"command": "F"}
```

### 3. encryption


**browser -> simulator**

```http
POST /client/press HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"command": "F", "user": "driver", "password": ""}
```

**Simulated client -> car**

```http
POST /car/command HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-User: driver

{"enc": "0f4d1a0c0c1f4c160b50175347255018"}
```

### 4. authentication and access control

**Browser -> simulator**

```http
POST /client/press HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"command": "F", "user": "student", "password": "<lab-password>"}
```

**Simulated client -> car**

```http
POST /car/command HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-User: student
X-Pass: <lab-password>
X-Digest-Alg: hmac-sha256
X-Digest: <authentication-tag>

{"command": "F"}
```

**browser GET** · 

```http
GET /hashes HTTP/1.1
Host: localhost:8000
```

### 5. maintenance access


**browser -> simulator**

```http
POST /client/press HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"command": "F", "user": "student", "password": "<lab-password>"}
```

**simulated client -> car**

```http
POST /car/command HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-User: student
X-Pass: <lab-password>
X-Digest-Alg: hmac-sha256
X-Digest: <authentication-tag>

{"command": "F"}
```

### 6. student solution


**browser -> simulator**

```http
POST /client/press HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{"command": "F", "user": "student", "password": "<lab-password>"}
```

**simulated client -> car**

```http
POST /car/command HTTP/1.1
Host: localhost:8000
Content-Type: application/json
X-User: student
X-Digest: <authentication-tag>

{"seq": 1, "time": 1797000000000000000, "nonce": "<nonce-hex>", "enc": "<ciphertext-hex>"}
```

**browser requests for the nine security checks** · start the checks, then read the results.

```http
POST /checks/run HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{}
```

```http
GET /checks/state HTTP/1.1
Host: localhost:8000
```
