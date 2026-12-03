# Why Move to Post-Quantum Cryptography Before Anyone Shows a Break in RSA?

[中文](2026-12-03-post-quantum-migration.md) · December 3, 2026 · [Original post by Baoyu](https://x.com/dotey/status/2128360975019475091)

**The U.S. government says AI companies disclosed findings affecting some cryptography in use today. It did not announce a break in RSA-2048.** In their [December 2 joint statement](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/), the Office of the National Cyber Director, NSA and CISA also said that, in their assessment with industry, the advances do not present a threat that is both immediate and widespread. They named no algorithm, gave no computing budget and reported no decryption of ordinary users’ traffic. Those omissions matter if you are trying to put a date on a practical break.

## Why act before there is a public demonstration?

Consider a hospital sending a record today that must remain confidential for ten years. An upgrade next year cannot recall a copy of today's encrypted traffic. Now consider a gateway that will accept firmware only if it carries a signature the hardware was built to recognize. Upgrading the hospital website won't teach the gateway to verify a new kind of signature. The first decision turns on how long the record must stay private; the second, on how hard the equipment is to replace. Neither requires guessing the date of a breakthrough.

![A migration protects new connections without changing copies of old ciphertext](imgs/post-quantum-migration/timeline.svg)

The [NSA notice for national security system operators and vendors](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/nsa-advises-immediate-transition-to-post-quantum-cryptography-to-protect-nation/) singles out both problems: adversaries already retain encrypted data for potential later decryption, and some firmware verification mechanisms and hardware roots of trust are difficult to change after purchase. The joint assessment asks how broad the threat is today. A procurement officer has to ask what will still be bolted to a rack a decade from now.

## Three sources, three different claims

| Source | What the public record establishes |
| --- | --- |
| [The three U.S. agencies](https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662453/joint-statement-from-oncd-nsa-and-cisa-on-recent-advances-in-cryptographic-and/) | Companies disclosed findings to the government. The statement does not identify the affected algorithms or the companies that made the discoveries. |
| [Amazon, Anthropic, Apple, Cloudflare, Google, Microsoft, OpenAI and Oracle](https://www.anthropic.com/news/joint-statement-post-quantum-cryptography) | All eight endorse faster migration to NIST's post-quantum standards. Eight signatures on a policy statement are not eight independent demonstrations of a cryptographic break. |
| [Cryptography engineer Filippo Valsorda](https://words.filippo.io/nsa-advisory/) | Reading the NSA's inventory priorities and interim options, he suspects some 256-bit elliptic curves are substantially weaker than believed. That is an attributed interpretation, not an attack result published by the NSA. |

There is also no basis in the joint statement for identifying the recent lattice research as the disclosed finding. Our [earlier article on that paper](../2026-12-01/2026-12-01-lattice-paper-title-hashes-en.md) concerns a mathematical result. Connecting it to a particular disclosure, let alone a compromised production system, would require separate evidence.

## Check the connection and the update path separately

For a website or VPN, start with one real connection. How do the client and the gateway establish a key? How does the gateway connect to the backend? [ML-KEM](https://csrc.nist.gov/pubs/fips/203/final) lets two parties establish a shared secret. Browser support does not cover the backend hop by inheritance, and ML-KEM does not sign firmware.

For a device fleet, follow one software update instead. Who signs it, what verifies it, and can an old device accept a new trust anchor? [ML-DSA](https://csrc.nist.gov/pubs/fips/204/final) creates and verifies digital signatures. Ask vendors which versions support the feature, when it is actually enabled, and how the installed fleet gets there. A “PQC supported” checkbox answers none of those questions.

For someone reading email on a phone, keeping the OS, browser and apps updated is a reasonable step; it isn't proof that every service has migrated. The more consequential decision belongs to whoever is buying the next decade's equipment. They don't need a date for the end of RSA to insist that the equipment can change algorithms.
