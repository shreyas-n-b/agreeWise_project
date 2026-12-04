# Privacy Audit: synthetic_acmefit

## Summary
This privacy policy has some big mixed messages and risks for your data. First, it says they never sell your data, but then admits they get paid by advertisers to share your fitness details and device IDs. Second, it promises to delete your account data in 30 days, but also says they keep your activity data forever. They also say they can refuse to let you see your data, keep your data on servers anywhere in the world, share it with unnamed partners, and might not tell you if there is a data breach. Be very careful with what you share.

## Checklist
1. Watch out for advertisers getting access to your fitness interests and device IDs even though the policy claims data is not sold.
> AcmeFit never sells your personal data to third parties.
2. Check how your activity data is handled since the policy gives conflicting promises about deleting it versus keeping it forever.
> If you close your account through the app settings, your personal data is permanently deleted within 30 days of account deletion.
3. Ask the company how to access your data since they claim they can review requests at their sole discretion.
> Users may also contact us to request access to their personal data, and we respond to such requests at our sole discretion.
4. Find out if you will be notified if your data is ever part of a security breach.
> However, AcmeFit does not notify users of data breaches unless its enterprise contracts specifically require such notification.
5. Ask where in the world your personal data might be stored and processed.
> Your personal data may be stored and processed on servers located in any country around the world.
6. Ask the company to name the selected partners they share your data with.
> In addition, we may share your personal data with selected partners for business purposes.

## Concerns
**[HIGH] sharing**: Disclosing user-level fitness and device data to advertisers in exchange for payment conflicts with accuracy and accountability obligations regarding data disclosures.
> However, AcmeFit receives payment from advertising partners in return for access to user-level data, including fitness interests and device identifiers, to support targeted promotions.
Law: DPDP-8(3)

**[HIGH] storage**: Retaining user activity data indefinitely for internal analytics after account deletion conflicts with the requirement to erase data when the purpose is no longer served or consent is withdrawn.
> Nevertheless, your activity data is kept indefinitely for analytics even after account deletion to improve our internal trend models.
Law: DPDP-8(7)

**[HIGH] user_rights**: Reserving sole discretion over whether to grant data access requests conflicts with the statutory right of access required by DPDP Section 11 and GDPR Article 15.
> Users may also contact us to request access to their personal data, and we respond to such requests at our sole discretion.
Law: DPDP-11

**[HIGH] user_rights**: Conditioning breach notifications on enterprise contracts violates the requirement to inform each affected user of a personal data breach under DPDP Section 8(6).
> However, AcmeFit does not notify users of data breaches unless its enterprise contracts specifically require such notification.
Law: DPDP-8(6)

**[HIGH] storage**: Unrestricted global storage without mentioning required data transfer safeguards or restrictions weakens compliance with GDPR Chapter V transfer principles and DPDP Section 16.
> Your personal data may be stored and processed on servers located in any country around the world.
Law: GDPR-44

**[MED] sharing**: Sharing personal data with undisclosed selected partners for general business purposes conflicts with transparency requirements to inform users of specific recipients and purposes.
> In addition, we may share your personal data with selected partners for business purposes.
Law: GDPR-13(1)

## Contradictions
Statement A:
> AcmeFit never sells your personal data to third parties.
Statement B:
> However, AcmeFit receives payment from advertising partners in return for access to user-level data, including fitness interests and device identifiers, to support targeted promotions.
The policy promises never to sell your data, but then admits to receiving payments from advertisers in exchange for access to your personal data.

Statement A:
> If you close your account through the app settings, your personal data is permanently deleted within 30 days of account deletion.
Statement B:
> Nevertheless, your activity data is kept indefinitely for analytics even after account deletion to improve our internal trend models.
One statement promises your data will be permanently deleted 30 days after closing your account, while another states your activity data is kept indefinitely after account deletion.

## Pipeline stats
- Statements: 19
- Flags: 6
- Contradictions: 2
- Calls: 12
- Tokens: 23418 in / 3057 out
- Elapsed: 15.0265s
