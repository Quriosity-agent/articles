# VAULT by Toolkit: Which Mix Did the Director Mean at 0:52?

[中文](2026-12-17-vault-toolkit.md) · [Product](https://vault.toolkit.music/) · [Security and data handling](https://vault.toolkit.music/security) · [Plan comparison](https://vault.toolkit.music/compare) · Reviewed December 17, 2026

The director wants a little more vocal at 0:52. The mixer opens the latest bounce. At 0:52 there's nothing but guitar. Both are right: the director heard mix three, and mix four lost eight seconds of intro. The line now starts at 0:44.

I'd use this hypothetical revision as a buying test. **Six months from now, can someone open the note and hear the exact recording that prompted it?**

VAULT by Toolkit organizes a music catalog around songs, with individual exports underneath. This review draws on the public product demos and documentation. I haven't uploaded a private catalog or tested version and link behavior inside a paid account.

## Three meanings of “latest”

![VAULT groups mixes and masters separately for Cymatic](imgs/vault-toolkit/mix.jpg)

*Source: VAULT's public demo. Mixes and masters have separate numbering sequences.*

On the demo page for “Cymatic,” Mix v3 predates Master v2. Sorting on the version suffix picks the wrong file. Sorting by date can fail just as badly: a director might have locked picture to an older mix while the distributor waits for a newer master.

For a film score, I'd keep three records:

| Question | Record |
|---|---|
| Where did we leave the work today? | Song, version family, bounce number and change notes |
| What did the director approve? | Specific recording, time-coded note, approver and date |
| What made it into the film? | File checksum, picture revision and the cue's timeline in-point |

The first row reflects the product's catalog. The other two are production records I'd keep alongside it. The music file and the edit timeline have separate clocks.

## Let notes travel back in time. Keep deliveries still.

![A discussion at 0:52 attached to Mix v3 in the VAULT demo](imgs/vault-toolkit/comments.jpg)

*Source: VAULT's public “My Sweet Angel” example. The thread sits on Mix v3. The reply points the listener to v4.*

The engineer's reply identifies both sides of the balance change, vocal and guitar, and tells the listener where to check it. Match levels, switch versions on the same lyric, then listen under dialogue. Making the entire track louder can masquerade as a clearer vocal. VAULT lists basic A/B on Free and reserves level matching and mono checks for Pro.

Discovery and delivery need opposite behaviors. While searching, I want a new slow instrumental to join the shortlist automatically. Smart playlists filter by tempo, status and custom fields; Pro also lets you search by a reference track. At delivery, I want the selection to stop moving. Before sending anything to a director, I'd upload a revision in a test project and replay the old link. Does it pin a file or follow updates? The public illustration doesn't settle that question.

Individual links let a sender track opens, plays and downloads. A replay spike might mark a favorite passage or dialogue that keeps getting buried. **A heatmap tells you where to ask a question. It can't sign off on the mix.**

## Where does an unreleased track go?

VAULT's [security disclosures](https://vault.toolkit.music/security) describe four different paths. These are vendor statements, not an independent audit.

| Operation | Data path |
|---|---|
| Detect tempo and key | Calculated in the browser. That applies to analysis; the uploaded recording still goes into cloud storage. |
| Search by sound | Runs on VAULT's servers, with no onward transfer to outside providers according to the company. |
| Auto-tag a track | A compressed excerpt of up to the first five minutes goes through OpenRouter to an AI provider. VAULT states zero retention for this operation. |
| Ask Conductor to organize a playlist | Messages and referenced catalog details go to OpenAI or a provider reached through OpenRouter. Users can review changes before applying them. |

For a three-and-a-half-minute single, the five-minute allowance can cover the entire recording. **No training, no retention after processing and no third-party transfer are different promises.** If outside AI processing is off limits, find out what triggers tagging and whether you can disable it before importing anything.

## A migration test for one song

At the annual USD rates displayed on the review date, Free includes 5 GB, Creator costs $99 for 250 GB and Pro starts at $259 for 1 TB, before tax. Creator covers passwords and link expiry. The case for Pro depends more on how often you need matched comparisons, sound search or watermarked downloads.

Start with a song cleared for testing, three mixes, an instrumental and a master. Ask a second person to leave a note. Shorten the intro, try the old link, revoke access and export the metadata. A CSV carrying titles and credits may not preserve a time-coded conversation. Hand the export to someone who missed the session. Can they find the director's version and play the right lyric? That's the test I'd run before moving the rest of the catalog.
