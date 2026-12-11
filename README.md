# JWT Brute-Force Toolkit

Command-line tool written in Python to decode JSON Web Tokens (JWT)
and, optionally, recover the HMAC secret they were signed with via a
dictionary attack.

## What it does

1. Decodes the header and payload of any JWT (base64url), with no
   need to know the key.
2. If given a wordlist (`-w`), it attempts to recreate the HMAC
   signature by trying each word as a possible secret key, in
   parallel across multiple threads, until one matches.
3. If a key is found, it generates a text report (`jwt_reporte.txt`)
   with the header, payload, signature, and the key found.

## Supported algorithms

Only symmetric algorithms (HMAC), since those are the only ones where
"guessing the key" makes sense:

| Algorithm | Supported |
|---|---|
| HS256 | Yes |
| HS384 | Yes |
| HS512 | Yes |
| RS256 / RS384 / RS512 (RSA) | No |
| ES256 / ES384 / ES512 (ECDSA) | No |
| `none` | No |

If the token uses an unsupported or asymmetric algorithm, the script
reports it and stops.

## Requirements

- Python 3.7 or higher
- Standard library only (`argparse`, `hashlib`, `hmac`, `base64`,
  `json`, `concurrent.futures`, `threading`). No `pip install` needed.

## Usage

```bash
# Decode only (no cracking attempt)
python3 jwt_tool.py -j "<your.jwt.token>"

# Decode + attempt brute force with a wordlist
python3 jwt_tool.py -j "<your.jwt.token>" -w rockyou.txt

# Adjusting the number of threads (default: 10)
python3 jwt_tool.py -j "<your.jwt.token>" -w rockyou.txt -t 50
```

### Options

| Flag | Description | Required |
|---|---|---|
| `-j`, `--jwt` | The full JWT to analyze | Yes |
| `-w`, `--wordlist` | Path to a wordlist (one word per line) | No |
| `-t`, `--threads` | Number of threads for the brute force (default `10`) | No |

If `-w` is not passed, the script only decodes the token and exits.

## Example output

```
[+] Decoded header:
{
  "alg": "HS256",
  "typ": "JWT"
}

[+] Decoded payload:
{
  "user": "admin",
  "role": "user"
}

[+] Real signature: dQw4w9WgXcQ...

[*] Algorithm: HS256
[*] Wordlist entries: 14344391
[*] Threads: 10
[*] Starting brute force...

[+] KEY FOUND: secret123

[+] Report saved to: jwt_reporte.txt
```

## About the report (`jwt_reporte.txt`)

Every time a brute force run is performed (with `-w`), a
`jwt_reporte.txt` file is generated (or overwritten) in the current
directory, containing the original JWT, the decoded header and
payload, the signature, and the key found (or `NO ENCONTRADA` if the
wordlist didn't contain the correct one).


## Known limitations

- The brute force only tries words exactly as they appear in the
  wordlist (no case variations, numeric suffixes, mutations, etc.).
- `Ctrl+C` stops the program immediately, without saving partial
  progress.
- It does not validate `exp`, `nbf`, or any other payload claims; it
  only decodes and attacks the signature.

# Tree of the repo: 


```
.
├── JWcrypt.py
└── README.md

```


