# Privacy Audit: spotify

## Summary
Hello! This privacy check found a few confusing things. First, the rules about overseas data sharing do not match up, so you cannot be sure if your data rights will be protected abroad. Second, the company says they can refuse to delete your data if they want it for themselves, and they might keep your information for a very long time for vague business reasons. Finally, they use your information to track you for tailored ads, and your community posts will be public for everyone to see, which makes deleting them much harder.

## Checklist
1. Ask the company which rules apply when your data is sent overseas.
> For example, they may not give you the same rights over your data.
2. Ask how to delete your data if the company claims its own interests are more important than your deletion requests.
> Spotify's interest in using the data overrides your interest in having it deleted.
3. Check your ad settings to see if you can turn off tailored advertising.
> Spotify is processing your personal data for tailored advertising
4. Remember that any community posts you make will be public and hard to erase completely.
> This will be publicly displayed to anyone who uses the Spotify Support Community.
5. Ask the company for a clear list of what business purposes require keeping your data.
> We keep your personal data only as long as necessary to provide you with the Spotify Service and for Spotify's legitimate and essential business purposes
6. Ask which specific types of data you are allowed to delete.
> It's your right to request that we delete certain of your personal data.
7. Ask how long specific types of data are kept for business purposes.
> We keep your personal data only as long as necessary to provide you with the Spotify Service and for Spotify's legitimate and essential business purposes, such as:
8. Check what data is kept until you delete your whole account, such as your streaming history.
> We keep some data until your Spotify account is deleted.

## Concerns
**[HIGH] user_rights**: This statement claims company interests override your right to data erasure, which conflicts with GDPR Article 17(1) requiring erasure unless overriding legitimate grounds exist or exceptions apply.
> Spotify's interest in using the data overrides your interest in having it deleted.
Law: GDPR-17(1)

**[MED] collection**: Tailored advertising involves profiling and tracking, which requires clear legal grounds or specific user consent under privacy laws.
> Spotify is processing your personal data for tailored advertising
Law: GDPR-6(4)

**[MED] sharing**: Making your community posts publicly visible makes controlling or erasing your personal data much harder, conflicting with your right to erasure under GDPR Article 17.
> This will be publicly displayed to anyone who uses the Spotify Support Community.
Law: GDPR-17(1)

**[MED] storage**: Retaining data for vague legitimate and essential business purposes beyond what is necessary violates the data minimisation and storage limitation principles under GDPR-5(1).
> We keep your personal data only as long as necessary to provide you with the Spotify Service and for Spotify's legitimate and essential business purposes
Law: GDPR-5(1)

**[MED] user_rights**: Limiting deletion to certain personal data may fall short of the broader right to erasure required under GDPR-17(1) when data is no longer necessary.
> It's your right to request that we delete certain of your personal data.
Law: GDPR-17(1)

**[MED] storage**: Retaining personal data for vague 'legitimate and essential business purposes' without clear limits conflicts with storage limitation and data minimization principles under GDPR Article 5(1).
> We keep your personal data only as long as necessary to provide you with the Spotify Service and for Spotify's legitimate and essential business purposes, such as:
Law: GDPR-5(1)

**[MED] storage**: Keeping data until account deletion regardless of whether the specific purpose has ended may conflict with the requirement to erase personal data when no longer necessary.
> We keep some data until your Spotify account is deleted.
Law: DPDP-8(7)

**[MED] storage**: Retaining streaming history for the entire life of an account for personalization purposes may conflict with storing data for no longer than necessary, unless properly justified by user consent or specific purposes.
> We also keep streaming history for the life of an account, for example, to provide retrospective playlists that users enjoy and personalised recommendations that take listening habits into account (for example, Your Time Capsule or Your Summer Rewind).
Law: GDPR-5(1)

## Contradictions
Statement A:
> For example, they may not give you the same rights over your data.
Statement B:
> These clauses require the third party to protect your data and to provide you with EU-level rights and protections.
One statement warns that international recipients may not grant you data rights, while another claims that contractual clauses require those third parties to provide EU-level rights and protections.

## Pipeline stats
- Statements: 77
- Flags: 8
- Contradictions: 1
- Calls: 28
- Tokens: 88624 in / 9149 out
- Elapsed: 212.5096s
