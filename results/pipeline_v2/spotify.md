# Privacy Audit: spotify

## Summary
Hello! Here is what you need to know about your data. First, the rules contradict themselves about whether your data goes to places with weak privacy laws or strong laws. Second, the company can refuse to delete your data if they want to keep using it. Third, they keep your streaming history and other information for as long as your account is alive, and sometimes even longer after you delete your account. Finally, they share your info globally, with other users, and with outside apps like Google Maps, which might store copies of it. This means you have less control over who sees your data and how long it stays online.

## Checklist
1. Ask the company to clarify whether your data is sent to countries with weaker privacy laws or officially approved ones.
> This includes processing of your data in countries whose data protection laws are not considered to be as strong as EU/EEA laws or the laws which apply where you live.
2. Ask the company why your deletion requests can be ignored if their business interests come first.
> Spotify's interest in using the data overrides your interest in having it deleted.
3. Ask how long your data is kept for essential business purposes since no clear time limit is given.
> We keep your personal data only as long as necessary to provide you with the Spotify Service and for Spotify's legitimate and essential business purposes
4. Watch out for open-ended data storage, as your streaming history is kept for the entire life of your account.
> We also keep streaming history for the life of an account, for example, to provide retrospective playlists that users enjoy and personalised recommendations that take listening habits into account (for example, Your Time Capsule or Your Summer Rewind).
5. Ask the company what specific safeguards protect your data when it is shared internationally.
> Because of the global nature of our business, Spotify shares your personal data internationally with the categories of recipients listed in Section 5 above.
6. Check which third-party apps like Google Maps might store copies of your information when you use them.
> When this sharing occurs, the third party service may store a copy of it to support their features.
7. Be aware that information you post in the support community will be publicly displayed to anyone.
> This will be publicly displayed to anyone who uses the Spotify Support Community.
8. Ask what specific data is kept for a limited period after you delete your account.
> We may also keep data that has been removed from the Spotify Service for a limited period of time.

## Concerns
**[HIGH] user_rights**: The statement asserts that the company's interests can override your right to have data deleted, which conflicts with GDPR Article 17(1) requiring erasure when data is no longer necessary or when valid objections override legitimate grounds.
> Spotify's interest in using the data overrides your interest in having it deleted.
Law: GDPR-17(1)

**[HIGH] storage**: Retaining personal data for essential business purposes is open-ended and vague, failing to ensure data is kept no longer than necessary under GDPR Article 5(1).
> We keep your personal data only as long as necessary to provide you with the Spotify Service and for Spotify's legitimate and essential business purposes
Law: GDPR-5(1)

**[HIGH] storage**: Under the GDPR, personal data must be kept for no longer than necessary for the purposes for which it is processed. Retaining data indefinitely for vague legitimate and essential business purposes creates uncertainty.
> We keep your personal data only as long as necessary to provide you with the Spotify Service and for Spotify's legitimate and essential business purposes, such as:
Law: GDPR-5(1)

**[HIGH] storage**: Under the GDPR, personal data must be kept for no longer than necessary for processing purposes. Keeping streaming history for the entire life of an account without a clear timeframe or deletion trigger creates open-ended retention.
> We also keep streaming history for the life of an account, for example, to provide retrospective playlists that users enjoy and personalised recommendations that take listening habits into account (for example, Your Time Capsule or Your Summer Rewind).
Law: GDPR-5(1)

**[HIGH] sharing**: International data transfers must ensure that the level of protection guaranteed by the GDPR is not undermined, which can be a concern when data moves globally.
> Because of the global nature of our business, Spotify shares your personal data internationally with the categories of recipients listed in Section 5 above.
Law: GDPR-44

**[HIGH] storage**: Processing data in countries with weaker data protection laws may undermine the level of protection required under the GDPR.
> This includes processing of your data in countries whose data protection laws are not considered to be as strong as EU/EEA laws or the laws which apply where you live.
Law: GDPR-44

**[HIGH] user_rights**: Data subjects have the right to be informed of appropriate safeguards when data is transferred internationally under the GDPR.
> For example, they may not give you the same rights over your data.
Law: GDPR-15(2)

**[MED] sharing**: Sharing personal data with third-party applications like Google Maps for verification involves external disclosures that must be transparent under Article 13(3) of the GDPR regarding further processing or purpose changes.
> In some cases, we may use a third party application to help you verify your address, such as Google Maps.
Law: GDPR-13(3)

**[MED] storage**: Allowing third-party services to store copies of shared data impacts data retention and further processing controls under Article 13(3) of the GDPR.
> When this sharing occurs, the third party service may store a copy of it to support their features.
Law: GDPR-13(3)

**[MED] sharing**: Making user data publicly displayed in a community forum makes future erasure under Article 17(2) of the GDPR challenging when copies are replicated.
> This will be publicly displayed to anyone who uses the Spotify Support Community.
Law: GDPR-17(2)

**[MED] sharing**: Sharing information with other users without naming specific recipients makes it unclear who receives your data, contrary to GDPR Article 15(1).
> To share information about your use of the Spotify Service with other Spotify users.
Law: GDPR-15(1)

**[MED] user_rights**: Limiting the right to delete to certain personal data weakens the absolute right to erasure under GDPR Article 17(1).
> It's your right to request that we delete certain of your personal data.
Law: GDPR-17(1)

**[MED] storage**: Retaining data after account deletion for undefined purposes limits your GDPR right to erasure.
> After your account is deleted, we keep some data for a longer time period but for very limited purposes.
Law: GDPR-17(1)

**[MED] storage**: Keeping removed data for a limited period without defining exact retention timeframes reduces transparency regarding your GDPR right to erasure.
> We may also keep data that has been removed from the Spotify Service for a limited period of time.
Law: GDPR-17(1)

## Contradictions
Statement A:
> This includes processing of your data in countries whose data protection laws are not considered to be as strong as EU/EEA laws or the laws which apply where you live.
Statement B:
> This means that these countries have adequate laws to protect personal data as determined by the European Commission.
One statement claims that data is transferred to countries with weaker data protection laws than the EU, while the other claims those countries have adequate laws determined by the European Commission.

## Pipeline stats
- Statements: 77
- Flags: 14
- Contradictions: 1
- Calls: 28
- Tokens: 91771 in / 9639 out
- Elapsed: 165.2188s
