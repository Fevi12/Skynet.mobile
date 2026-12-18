# SKYNET Digital Forensics & Evidence Lab

## Purpose and boundary

This is a defensive, offline evidence-integrity workflow for files the operator is authorized to examine. The first implementation hashes one explicitly selected regular file with streaming SHA-256 and writes a private, non-overwriting JSON manifest containing a case label, examiner label, file name, size, timestamp, digest and a hash-chain record. Verification checks the manifest chain and can optionally re-hash the evidence file.

It is **not** a forensic disk imager, mobile extraction tool, deleted-file recovery engine, spyware, remote collector, or court-certified chain-of-custody system. A hash proves that bytes match a recorded digest; it does not prove who collected them, when the original was created, or that handling was legally valid. Preserve original media, document custody independently, work from verified copies, and follow applicable law and organizational policy.

## Run locally

From the repository root:

```bash
python3 -m skynet_core.dfir_evidence add ./authorized-evidence.bin ./case-001.json --case LAB-001 --examiner "Analyst" --notes "Authorized lab copy"
python3 -m skynet_core.dfir_evidence verify ./case-001.json --evidence ./authorized-evidence.bin
python3 -m unittest tests.test_dfir_evidence -v
```

The tool reads one named regular file only, rejects a final-component symlink, enforces a 2 GiB per-file limit, never modifies the evidence source, refuses to overwrite an existing manifest and stores the manifest with owner-only permissions where supported. It does not recursively enumerate directories or transmit evidence.

## Autopsy and Sleuth Kit

Autopsy and The Sleuth Kit are desktop forensic-analysis tools. They are not Android APK dependencies and should not be installed on the OnePlus phone through Termux as if they were ordinary Android apps. Use a dedicated, supported Linux workstation or isolated forensic VM, install from the projects' current official release instructions, and validate package signatures/checksums. Do not assume that `apt install autopsy` or a generic `./configure && make` sequence is available or correct on every Linux release.

Suggested authorized workflow:
1. Create a case in Autopsy on a dedicated workstation.
2. Use a verified forensic image or an authorized test image; preserve the original.
3. Record source, acquisition method, tool/version, operator, timestamps and hashes.
4. Analyze a working copy; document tool settings and findings.
5. Export reports and retain originals, manifests and audit notes separately.

## Related open-source tools (optional, not bundled)

- Autopsy / The Sleuth Kit: filesystem and forensic image analysis.
- Guymager: forensic disk acquisition on supported Linux workstations.
- ExifTool: metadata inspection of explicitly selected files.
- Wireshark and Zeek: analysis of traffic from networks you own or are authorized to monitor.
- Volatility 3: memory-image analysis where acquisition is authorized.
- TheHive: incident case coordination; deployment requires its own security review.

OSINT tools such as theHarvester, Recon-ng, Sherlock and SpiderFoot are not enabled as automatic target-discovery functions in SKYNET. Any future connector must use explicit, authorized scope, rate limits, source attribution, data minimization and human review. Password-auditing tools must be limited to hashes and systems the operator owns or is expressly authorized to test. No covert surveillance, credential theft, exploitation, unauthorized interception or person tracking is in scope.

## Integration status

- Evidence manifest and verification: implemented in the Python core.
- Automated unit tests: added; CI result must be checked on the latest branch head.
- Android evidence intake and case manager: separate existing local modules; no automatic cross-store synchronization is claimed.
- Autopsy desktop integration: documented workflow only; no Autopsy binary is bundled or run by SKYNET.
- Legal admissibility: not certified; consult qualified forensic and legal professionals for evidential procedures.
