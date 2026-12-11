# Label mapping per dataset (raw-row counts on the published fixed split)

## KDD99

| Original label | Mapped category | Confidence | Train | Test |
|---|---|---|---|---|
| normal. | BENIGN | High | 778,225 | 194,556 |
| guess_passwd. | Brute Force | High | 42 | 11 |
| ftp_write. | Credential/Access Attack | Medium | 6 | 2 |
| imap. | Credential/Access Attack | High | 10 | 2 |
| multihop. | Credential/Access Attack | Medium | 6 | 1 |
| back. | DoS | High | 1,762 | 441 |
| land. | DoS | High | 17 | 4 |
| neptune. | DoS | High | 857,614 | 214,403 |
| pod. | DoS | High | 211 | 53 |
| smurf. | DoS | High | 2,246,308 | 561,578 |
| teardrop. | DoS | High | 783 | 196 |
| buffer_overflow. | Exploitation | High | 24 | 6 |
| warezclient. | Other | Medium | 816 | 204 |
| warezmaster. | Other | Medium | 16 | 4 |
| loadmodule. | Privilege Escalation | High | 7 | 2 |
| perl. | Privilege Escalation | High | 2 | 1 |
| rootkit. | Privilege Escalation | High | 8 | 2 |
| ipsweep. | Probe/Reconnaissance | High | 9,985 | 2,496 |
| nmap. | Probe/Reconnaissance | High | 1,853 | 463 |
| portsweep. | Probe/Reconnaissance | High | 8,330 | 2,083 |
| satan. | Probe/Reconnaissance | High | 12,714 | 3,178 |
| spy. | Probe/Reconnaissance | Low | 2 | 0 |
| phf. | Web Attack | High | 3 | 1 |

## NSL-KDD

| Original label | Mapped category | Confidence | Train | Test |
|---|---|---|---|---|
| normal | BENIGN | High | 67,343 | 9,711 |
| guess_passwd | Brute Force | High | 53 | 1,231 |
| snmpguess | Brute Force | High | 0 | 331 |
| ftp_write | Credential/Access Attack | Medium | 8 | 3 |
| imap | Credential/Access Attack | High | 11 | 1 |
| multihop | Credential/Access Attack | Medium | 7 | 18 |
| snmpgetattack | Credential/Access Attack | Medium | 0 | 178 |
| xlock | Credential/Access Attack | Medium | 0 | 9 |
| xsnoop | Credential/Access Attack | High | 0 | 4 |
| apache2 | DoS | High | 0 | 737 |
| back | DoS | High | 956 | 359 |
| land | DoS | High | 18 | 7 |
| mailbomb | DoS | High | 0 | 293 |
| neptune | DoS | High | 41,214 | 4,657 |
| pod | DoS | High | 201 | 41 |
| processtable | DoS | High | 0 | 685 |
| smurf | DoS | High | 2,646 | 665 |
| teardrop | DoS | High | 892 | 12 |
| udpstorm | DoS | High | 0 | 2 |
| buffer_overflow | Exploitation | High | 30 | 20 |
| named | Exploitation | High | 0 | 17 |
| sendmail | Exploitation | High | 0 | 14 |
| sqlattack | Exploitation | High | 0 | 2 |
| httptunnel | Other | Low | 0 | 133 |
| warezclient | Other | Medium | 890 | 0 |
| warezmaster | Other | Medium | 20 | 944 |
| worm | Other | Low | 0 | 2 |
| loadmodule | Privilege Escalation | High | 9 | 2 |
| perl | Privilege Escalation | High | 3 | 2 |
| ps | Privilege Escalation | High | 0 | 15 |
| rootkit | Privilege Escalation | High | 10 | 13 |
| xterm | Privilege Escalation | High | 0 | 13 |
| ipsweep | Probe/Reconnaissance | High | 3,599 | 141 |
| mscan | Probe/Reconnaissance | High | 0 | 996 |
| nmap | Probe/Reconnaissance | High | 1,493 | 73 |
| portsweep | Probe/Reconnaissance | High | 2,931 | 157 |
| saint | Probe/Reconnaissance | High | 0 | 319 |
| satan | Probe/Reconnaissance | High | 3,633 | 735 |
| spy | Probe/Reconnaissance | Low | 2 | 0 |
| phf | Web Attack | High | 4 | 2 |

## UNSW-NB15

| Original label | Mapped category | Confidence | Train | Test |
|---|---|---|---|---|
| Normal | BENIGN | High | 56,000 | 37,000 |
| Worms | Botnet | Medium | 130 | 44 |
| DoS | DoS | High | 12,264 | 4,089 |
| Exploits | Exploitation | High | 33,393 | 11,132 |
| Shellcode | Exploitation | High | 1,133 | 378 |
| Backdoor | Infiltration | Medium | 1,746 | 583 |
| Fuzzers | Other | Medium | 18,184 | 6,062 |
| Generic | Other | Medium | 40,000 | 18,871 |
| Analysis | Probe/Reconnaissance | High | 2,000 | 677 |
| Reconnaissance | Probe/Reconnaissance | High | 10,491 | 3,496 |

## CIC-IDS2017

| Original label | Mapped category | Confidence | Train | Test |
|---|---|---|---|---|
| BENIGN | BENIGN | High | 1,818,474 | 454,623 |
| Bot | Botnet | High | 1,573 | 393 |
| FTP-Patator | Brute Force | High | 6,350 | 1,588 |
| SSH-Patator | Brute Force | High | 4,718 | 1,179 |
| Web Attack ï¿½ Brute Force | Brute Force | High | 1,205 | 302 |
| DDoS | DDoS | High | 102,422 | 25,605 |
| DoS GoldenEye | DoS | High | 8,234 | 2,059 |
| DoS Hulk | DoS | High | 184,858 | 46,215 |
| DoS Slowhttptest | DoS | High | 4,399 | 1,100 |
| DoS slowloris | DoS | High | 4,637 | 1,159 |
| Heartbleed | Exploitation | High | 9 | 2 |
| Infiltration | Infiltration | High | 29 | 7 |
| PortScan | Probe/Reconnaissance | High | 127,144 | 31,786 |
| Web Attack ï¿½ Sql Injection | Web Attack | High | 17 | 4 |
| Web Attack ï¿½ XSS | Web Attack | High | 522 | 130 |

## CSE-CIC-IDS2018

| Original label | Mapped category | Confidence | Train | Test |
|---|---|---|---|---|
| Benign | BENIGN | High | 4,263,202 | 1,065,806 |
| Bot | Botnet | High | 115,628 | 28,907 |
| FTP-BruteForce | Brute Force | High | 43 | 10 |
| SSH-Bruteforce | Brute Force | High | 75,238 | 18,810 |
| DDOS attack-HOIC | DDoS | High | 159,089 | 39,772 |
| DDOS attack-LOIC-UDP | DDoS | High | 1,384 | 346 |
| DDoS attacks-LOIC-HTTP | DDoS | High | 460,291 | 115,073 |
| DoS attacks-GoldenEye | DoS | High | 33,125 | 8,281 |
| DoS attacks-Hulk | DoS | High | 116,159 | 29,040 |
| DoS attacks-SlowHTTPTest | DoS | High | 44 | 11 |
| DoS attacks-Slowloris | DoS | High | 7,926 | 1,982 |
| Infilteration | Infiltration | High | 94,786 | 23,697 |
| Brute Force -Web | Web Attack | High | 455 | 113 |
| Brute Force -XSS | Web Attack | High | 183 | 46 |
| SQL Injection | Web Attack | High | 68 | 17 |

## UWF ZeekData

| Original label | Mapped category | Confidence | Train | Test |
|---|---|---|---|---|
| True | ATTACK | High | 0 | 0 |
| False | BENIGN | High | 0 | 0 |
| none | BENIGN | (not in CSV; rule-based benign) | 766,487 | 191,622 |
| normal | BENIGN | High | 0 | 0 |
| Command and Control | Botnet | Medium | 0 | 0 |
| Credential Access | Credential/Access Attack | High | 696,951 | 174,237 |
| Impact | DoS | Medium | 0 | 0 |
| Execution | Exploitation | Medium | 0 | 0 |
| Initial Access | Infiltration | Medium | 8,495 | 2,167 |
| Collection | Other | Low | 0 | 0 |
| Defense Evasion | Other | Low | 4,821 | 1,227 |
| Exfiltration | Other | Medium | 456 | 103 |
| Lateral Movement | Other | Medium | 0 | 0 |
| Persistence | Other | (not in CSV) | 4,859 | 1,189 |
| Privilege Escalation | Privilege Escalation | High | 4,822 | 1,226 |
| Discovery | Probe/Reconnaissance | High | 0 | 0 |
| Reconnaissance | Probe/Reconnaissance | High | 46,514 | 11,581 |
