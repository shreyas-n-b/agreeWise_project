# AgreeWise Comparison (v0 vs v1 vs v2)

## Table 1: System Summary per Policy

| Policy | System | Issues (Full/Partial/Total) | Flags | Flag Precision (Extras) | Fabricated Quotes | Citations (in_corpus/outside/unparsed/none) | Calls | Input Tokens | Output Tokens | Elapsed (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic_acmefit | v0 | 4/1/7 | 5 | 1.00 (0) | 0/11 | 4/1/0/0 | 1 | 1102 | 1122 | 0.0776 |
| synthetic_acmefit | v1 | 6/0/7 | 6 | 1.00 (0) | 0/16 | 6/0/0/0 | 12 | 23418 | 3057 | 15.0265 |
| synthetic_acmefit | v2 | 6/0/7 | 7 | 0.86 (1) | 0/19 | 7/0/0/0 | 13 | 26260 | 3207 | 97.5051 |
| spotify | v0 | 2/0/9 | 2 | 1.00 (0) | 0/5 | 2/0/0/0 | 1 | 3447 | 574 | 11.0507 |
| spotify | v1 | 2/0/9 | 8 | 0.25 (6) | 0/18 | 8/0/0/0 | 28 | 88624 | 9149 | 212.5096 |
| spotify | v2 | 7/0/9 | 14 | 0.50 (7) | 0/24 | 14/0/0/0 | 28 | 91771 | 9639 | 165.2188 |
| whatsapp | v0 | 0/0/11 | 2 | 0.00 (2) | 0/4 | 2/0/0/0 | 1 | 3151 | 587 | 11.1135 |
| whatsapp | v1 | 4/0/11 | 9 | 0.44 (5) | 0/17 | 9/0/0/0 | 28 | 87547 | 10021 | 218.5422 |
| whatsapp | v2 | 7/0/11 | 15 | 0.47 (8) | 0/22 | 15/0/0/0 | 28 | 92248 | 10176 | 174.4051 |

## Table 2: Per-Issue Comparison

| Policy | ID | Type | v0 Result | v1 Result | v1 Loss Stage | v2 Result | v2 Loss Stage |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic_acmefit | I1 | flag | caught | caught | - | caught | - |
| synthetic_acmefit | I2 | contradiction | partial | full | - | full | - |
| synthetic_acmefit | I3 | contradiction | full | full | - | full | - |
| synthetic_acmefit | I4 | flag | none | none | grounding (flag=False, risk=low, law_ref=DPDP-9, retrieved=['GDPR-13(1)', 'DPDP-9', 'GDPR-13(3)', 'DPDP-12']) | none | grounding (flag=False, risk=low, law_ref=DPDP-9, retrieved=['GDPR-8(1)', 'GDPR-13(1)', 'DPDP-9', 'DPDP-2(f)']) |
| synthetic_acmefit | I5 | flag | caught | caught | - | caught | - |
| synthetic_acmefit | I6 | flag | caught | caught | - | caught | - |
| synthetic_acmefit | I7 | flag | none | caught | - | caught | - |
| spotify | S1 | flag | caught | none | grounding (flag=False, risk=low, law_ref=GDPR-44, retrieved=['GDPR-44', 'GDPR-15(2)', 'DPDP-16', 'DPDP-7(e)']) | caught | - |
| spotify | S2 | flag | none | caught | - | caught | - |
| spotify | S3 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-17(3), retrieved=['GDPR-17(3)', 'GDPR-17(1)', 'DPDP-8(7)', 'DPDP-12']) | caught | - |
| spotify | S4 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-17(1), retrieved=['GDPR-17(3)', 'GDPR-17(1)', 'DPDP-8(7)', 'DPDP-12']) | caught | - |
| spotify | S5 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-6(1), retrieved=['GDPR-6(1)', 'GDPR-6(3)', 'DPDP-4', 'DPDP-7(a)']) | none | grounding (flag=False, risk=low, law_ref=GDPR-6(1), retrieved=['GDPR-6(1)', 'GDPR-6(3)', 'DPDP-4', 'DPDP-7(a)']) |
| spotify | S6 | flag | caught | caught | - | caught | - |
| spotify | S7 | flag | none | none | grounding (flag=False, risk=low, law_ref=DPDP-7(a), retrieved=['GDPR-15(3)', 'GDPR-13(3)', 'DPDP-8(3)', 'DPDP-7(a)']) | caught | - |
| spotify | S8 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-13(3), retrieved=['GDPR-13(3)', 'DPDP-7(b)', 'GDPR-15(1)', 'DPDP-7(e)']) | caught | - |
| spotify | S9 | flag | none | none | grounding (flag=False, risk=low, law_ref=DPDP-9, retrieved=['DPDP-9', 'GDPR-15(1)', 'GDPR-13(1)', 'DPDP-16']) | none | grounding (flag=False, risk=low, law_ref=GDPR-8(1), retrieved=['GDPR-8(1)', 'DPDP-2(f)', 'DPDP-9', 'GDPR-15(1)']) |
| whatsapp | W1 | flag | none | caught | - | caught | - |
| whatsapp | W2 | flag | none | caught | - | caught | - |
| whatsapp | W3 | flag | none | none | grounding (flag=False, risk=low, law_ref=no_provision_found, retrieved=['DPDP-7(h)', 'GDPR-13(3)', 'GDPR-13(1)', 'DPDP-7(g)']) | none | grounding (flag=False, risk=low, law_ref=no_provision_found, retrieved=['DPDP-7(h)', 'GDPR-13(3)', 'GDPR-13(1)', 'DPDP-7(g)']) |
| whatsapp | W4 | flag | none | caught | - | caught | - |
| whatsapp | W5 | flag | none | none | extraction | none | extraction |
| whatsapp | W6 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-5(1), retrieved=['GDPR-5(1)', 'GDPR-17(3)', 'DPDP-7(d)', 'DPDP-8(7)']) | caught | - |
| whatsapp | W7 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-13(2), retrieved=['GDPR-5(1)', 'GDPR-13(2)', 'DPDP-8(7)', 'DPDP-8(8)']) | caught | - |
| whatsapp | W8 | flag | none | caught | - | caught | - |
| whatsapp | W9 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-17(1), retrieved=['GDPR-17(2)', 'GDPR-17(1)', 'DPDP-12', 'DPDP-8(7)']) | none | grounding (flag=False, risk=low, law_ref=GDPR-17(1), retrieved=['GDPR-17(2)', 'GDPR-17(1)', 'DPDP-12', 'DPDP-8(7)']) |
| whatsapp | W10 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-44, retrieved=['GDPR-15(2)', 'GDPR-44', 'DPDP-16', 'DPDP-7(e)']) | caught | - |
| whatsapp | W11 | flag | none | none | grounding (flag=False, risk=low, law_ref=GDPR-13(1), retrieved=['GDPR-13(1)', 'GDPR-13(3)', 'DPDP-7(g)', 'DPDP-7(i)']) | none | grounding (flag=False, risk=low, law_ref=GDPR-13(1), retrieved=['GDPR-13(1)', 'GDPR-13(3)', 'DPDP-7(g)', 'DPDP-7(i)']) |

## Table 3: Pipeline Validator and Stage Counts per Policy

| Policy | System | Windows | Statements | Extract (inv/ret/drop) | Ground (cite_inv/cite_drop/ungr/miss) | Contradictions (grp/prop/conf) |
| --- | --- | --- | --- | --- | --- | --- |
| synthetic_acmefit | v1 | 2 | 19 | 0/0/0 | 0/0/0/0 | 5/4/2 |
| synthetic_acmefit | v2 | 2 | 19 | 0/0/0 | 1/0/0/0 | 5/3/2 |
| spotify | v1 | 8 | 77 | 3/1/3 | 0/0/0/0 | 5/1/1 |
| spotify | v2 | 8 | 77 | 3/1/3 | 0/0/0/0 | 5/3/1 |
| whatsapp | v1 | 7 | 78 | 3/1/0 | 0/0/0/0 | 6/1/0 |
| whatsapp | v2 | 7 | 78 | 3/1/0 | 0/0/0/0 | 6/1/0 |

## Extra flags for manual review

### synthetic_acmefit (v0)
- None.

### synthetic_acmefit (v1)
- None.

### synthetic_acmefit (v2)
- We apply basic administrative procedures to manage internal access to our production systems.

### spotify (v0)
- None.

### spotify (v1)
- Spotify is processing your personal data for tailored advertising
- This will be publicly displayed to anyone who uses the Spotify Support Community.
- We keep your personal data only as long as necessary to provide you with the Spotify Service and for
- It's your right to request that we delete certain of your personal data.
- We keep your personal data only as long as necessary to provide you with the Spotify Service and for
- We keep some data until your Spotify account is deleted.

### spotify (v2)
- This will be publicly displayed to anyone who uses the Spotify Support Community.
- To share information about your use of the Spotify Service with other Spotify users.
- We keep your personal data only as long as necessary to provide you with the Spotify Service and for
- It's your right to request that we delete certain of your personal data.
- We keep your personal data only as long as necessary to provide you with the Spotify Service and for
- Because of the global nature of our business, Spotify shares your personal data internationally with
- For example, they may not give you the same rights over your data.

### whatsapp (v0)
- Even if you do not use our location-related features, we use IP addresses and other information like
- Your information may, for example, be transferred or transmitted to, or stored and processed in, the

### whatsapp (v1)
- WhatsApp must receive or collect some information to operate, provide, improve, understand, customiz
- You can use the contact upload feature and provide us, if permitted by applicable laws, with the pho
- You share your information as you use and communicate through our Services, and we share your inform
- When you or others use third-party services or other Meta Company Products that are integrated with 
- If you interact with a third-party service or another Meta Company Product linked through our Servic

### whatsapp (v2)
- WhatsApp must receive or collect some information to operate, provide, improve, understand, customiz
- You can use the contact upload feature and provide us, if permitted by applicable laws, with the pho
- You share your information as you use and communicate through our Services, and we share your inform
- We work with third-party service providers and other Meta Companies to help us operate, provide, imp
- When you or others use third-party services or other Meta Company Products that are integrated with 
- If you interact with a third-party service or another Meta Company Product linked through our Servic
- WhatsApp shares information globally, both internally within the Meta Companies and externally with 
- Your information may, for example, be transferred or transmitted to, or stored and processed in, the

## Notes

- Citations: `in_corpus` means the cited ID or section is verifiable in `provisions.json`, not that the legal interpretation is necessarily correct.
- Cost metrics: `elapsed_seconds` includes API rate-limit waits and cache hits, so `calls`, `input_tokens`, and `output_tokens` are the primary cost metrics.
- Provenance: v2 reused the v1 extraction from cache, so v1 to v2 differs only in the grounding prompt, the contradiction prompt and the corpus additions; v2 was designed after seeing the v1 failures on the real policies, so it is not a clean held-out result.
