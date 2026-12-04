# Privacy Audit: synthetic_ledgerleaf

## Summary
Hello! We checked the rules for your data. The main problem is that the rules contradict each other. One part says they only take what is needed, but another part takes your app list to learn your interests. Also, the rules contradict themselves about exporting your data: one part says it is free for everyone, while another says it is only for paid users. Other worries include sharing your purchase history with partners, keeping your data as long as they want, and only letting you delete your account in the first month. They also save your bank password in plain text, do not check your age, and assume you agree just by installing the app.

## Checklist
1. Check if you are on a paid plan before expecting to export your data, as the rules give conflicting information about free exports.
> You can export all of your data at any time, free of charge.
2. Ask the company why they collect your installed app list to learn your interests when they claim to only collect what is needed.
> We collect only the information that is needed to provide the app.
3. Ask how to stop them from sharing your purchase history with third-party partners.
> We may share your transaction history with affiliates and business partners for any purpose they consider useful.
4. Ask the company how long they plan to keep your purchase information and if you can request earlier deletion.
> We keep your transaction data for as long as we consider it commercially useful to us.
5. Submit any request to delete your data within the first thirty days of opening your account.
> Requests to delete your data are accepted only during the first 30 days after you open your account.
6. Avoid saving your bank login credentials in the app since they are stored in plain text.
> Your bank login credentials are stored in our database in plain text so that we can refresh your accounts quickly.
7. Be aware that simply installing the app is treated as your agreement to all of these terms.
> By installing the app you agree to the practices described in this policy.
8. Confirm your age meets the sixteen-and-over requirement, as the app does not verify it.
> LedgerLeaf is intended for people aged 16 and over, and we do not check the age you give us.

## Concerns
**[HIGH] collection**: Collecting unrelated device data for broad profiling goes beyond what is permitted under GDPR Article 13(1) without proper notice of processing purposes and specific legal bases.
> We also collect a list of the other apps installed on your phone so that we can learn about your interests.
Law: GDPR-13(1)

**[HIGH] sharing**: Sharing transaction history with third parties for any purpose they consider useful violates purpose limitation principles and does not align with GDPR Article 13(1) or DPDP requirements.
> We may share your transaction history with affiliates and business partners for any purpose they consider useful.
Law: GDPR-13(1)

**[HIGH] storage**: According to the GDPR, personal data must not be kept longer than necessary for the purposes for which it is processed. Keeping data for as long as the company finds it commercially useful violates this storage limitation.
> We keep your transaction data for as long as we consider it commercially useful to us.
Law: GDPR-5(1)

**[HIGH] user_rights**: Under the GDPR, data subjects have the right to erasure of their personal data without undue delay when grounds apply, such as the withdrawal of consent. Restricting deletion requests to only the first 30 days unlawfully limits this right.
> Requests to delete your data are accepted only during the first 30 days after you open your account.
Law: GDPR-17(1)

**[HIGH] storage**: Storing bank credentials in plain text fails to take appropriate technical measures to ensure security, violating DPDP Act 2023 security safeguards.
> Your bank login credentials are stored in our database in plain text so that we can refresh your accounts quickly.
Law: DPDP-8(5)

**[MED] user_rights**: Implied consent upon installation lacks clarity and active choice requirements under India's Digital Personal Data Protection Act.
> By installing the app you agree to the practices described in this policy.
Law: DPDP-6(1)

**[MED] user_rights**: Failing to verify the age of users while stating an age limit leaves children's data inadequately protected under the GDPR.
> LedgerLeaf is intended for people aged 16 and over, and we do not check the age you give us.
Law: GDPR-8(1)

**[MED] user_rights**: Restricting data export to a paid plan limits your GDPR right to obtain a copy of your personal data.
> Data export is available only to customers on the Premium plan.
Law: GDPR-15(3)

## Contradictions
Statement A:
> We collect only the information that is needed to provide the app.
Statement B:
> We also collect a list of the other apps installed on your phone so that we can learn about your interests.
The policy states it only collects what is needed to run the app, but also admits to collecting your installed app list just to learn your interests.

Statement A:
> You can export all of your data at any time, free of charge.
Statement B:
> Data export is available only to customers on the Premium plan.
One statement promises that any user can export their data for free at any time, while the other restricts this feature exclusively to Premium plan customers.

## Pipeline stats
- Statements: 26
- Flags: 8
- Contradictions: 2
- Calls: 14
- Tokens: 30981 in / 3751 out
- Elapsed: 107.9989s
