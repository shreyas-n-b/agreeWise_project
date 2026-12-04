# Privacy Audit: synthetic_acmefit

## Summary
This privacy check shows a few big problems. First, the rules do not match up. The company says it never sells your data, but then says it gets paid by advertisers to share your fitness details and device IDs. It also says your account data is deleted in thirty days, but then says your activity data is kept forever. Second, your data can be shared with random business partners and sent to servers anywhere in the world. Also, the company keeps your data forever for trend models, refuses to notify you about data leaks unless contracts require it, and only gives you access to your data if they feel like it.

## Checklist
1. Ask the company why it shares your fitness data and device IDs with advertisers for payment while claiming it never sells data.
> AcmeFit never sells your personal data to third parties.
2. Ask the company to clarify if your activity data is really kept forever after you delete your account.
> If you close your account through the app settings, your personal data is permanently deleted within 30 days of account deletion.
3. Ask the company to list all the selected partners it shares your personal data with.
> In addition, we may share your personal data with selected partners for business purposes.
4. Check how your fitness interests and device identifiers are used for targeted promotions.
> However, AcmeFit receives payment from advertising partners in return for access to user-level data, including fitness interests and device identifiers, to support targeted promotions.
5. Ask the company to delete all your activity data permanently when you close your account.
> Nevertheless, your activity data is kept indefinitely for analytics even after account deletion to improve our internal trend models.
6. Ask the company to guarantee you can access your personal data instead of leaving it to their sole discretion.
> Users may also contact us to request access to their personal data, and we respond to such requests at our sole discretion.
7. Ask the company to promise to notify you if there is a data breach.
> However, AcmeFit does not notify users of data breaches unless its enterprise contracts specifically require such notification.
8. Ask where your personal data is stored around the world and what rules protect it.
> Your personal data may be stored and processed on servers located in any country around the world.

## Concerns
**[HIGH] sharing**: This statement lets the company share personal data with undefined partners for broad business purposes, which conflicts with GDPR Article 13(1) requiring clear notice about specific recipients.
> In addition, we may share your personal data with selected partners for business purposes.
Law: GDPR-13(1)

**[HIGH] sharing**: Sharing user data with advertising partners for targeted promotions goes beyond the original collection purpose without adequate transparency under GDPR Article 13.
> However, AcmeFit receives payment from advertising partners in return for access to user-level data, including fitness interests and device identifiers, to support targeted promotions.
Law: GDPR-13(3)

**[HIGH] storage**: This statement keeps activity data indefinitely after account deletion for analytics, violating the principle in GDPR Article 17(1) that data must be erased when no longer necessary.
> Nevertheless, your activity data is kept indefinitely for analytics even after account deletion to improve our internal trend models.
Law: GDPR-17(1)

**[HIGH] user_rights**: Conditioning access requests on the company's sole discretion conflicts with the user's rights under GDPR Article 15.
> Users may also contact us to request access to their personal data, and we respond to such requests at our sole discretion.
Law: GDPR-15(1)

**[HIGH] user_rights**: Failing to notify users of data breaches unless required by enterprise contracts undermines the statutory requirement to inform each affected Data Principal under the DPDP Act.
> However, AcmeFit does not notify users of data breaches unless its enterprise contracts specifically require such notification.
Law: DPDP-8(6)

**[HIGH] storage**: Storing and processing data globally without specifying protections or adherence to transfer rules undermines the general principles for international transfers under GDPR Article 44.
> Your personal data may be stored and processed on servers located in any country around the world.
Law: GDPR-44

**[MED] security**: Relying on basic procedures without detailing technical and organizational measures falls short of ensuring a level of security appropriate to the risk under GDPR Article 32.
> We apply basic administrative procedures to manage internal access to our production systems.
Law: GDPR-32(1)

## Contradictions
Statement A:
> AcmeFit never sells your personal data to third parties.
Statement B:
> However, AcmeFit receives payment from advertising partners in return for access to user-level data, including fitness interests and device identifiers, to support targeted promotions.
The company promises it never sells personal data, but later admits to giving partners access to user data in exchange for payment, which is effectively a sale.

Statement A:
> If you close your account through the app settings, your personal data is permanently deleted within 30 days of account deletion.
Statement B:
> Nevertheless, your activity data is kept indefinitely for analytics even after account deletion to improve our internal trend models.
One statement promises complete deletion of your data within thirty days of closing your account, while the other states that your activity data is kept indefinitely after deletion.

## Pipeline stats
- Statements: 19
- Flags: 7
- Contradictions: 2
- Calls: 13
- Tokens: 26260 in / 3207 out
- Elapsed: 97.5051s
