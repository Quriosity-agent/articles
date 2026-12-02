# From a Chair Taped to the Floor to a Radio in the Earcup: How Tacit Reads Silent Speech

[中文](2026-12-01-tacit-silent-speech.md) · [Tyler Benster’s announcement and demo](https://x.com/tbenst/status/2127779433050501417) · Announced December 1, 2026; checked December 2

One piece of equipment in an early Tacit demo had to be taped down: the chair. According to co-founder Guy Wilson’s [engineering account](https://www.tacit.ai/journal/chasing-silent-speech), the radio prototype was sensitive enough to motion that the team fastened the demo chair to the floor. That detail captures a harder problem than the launch slogan does. A useful pair of headphones has to pick up the tiny movement that distinguishes one word from another without treating a shift in the wearer’s seat as speech.

![Early Abra headphones connected by cables to benchtop equipment](imgs/tacit-silent-speech/abra.jpg)

*Abra on the bench. Photo from [Tacit’s engineering journal](https://www.tacit.ai/journal/chasing-silent-speech); not a production unit or a hands-on test for this article.*

## What the earcups measure

A microphone needs pressure waves from a voice. Tacit asks the wearer to articulate the words without voicing them. According to the company’s [technology description](https://www.tacit.ai/technology), sensors in both earcups transmit and receive faint radio waves. The lips, tongue and jaw alter the signals as they move; a model infers words from those changes. It does not need a camera facing the lips, and a thought the wearer never articulates is not its input. Once decoded, the words can go into a draft message or become a prompt or command.

The team first tried electrodes that measured muscle activity at the skin. Moving them away from conspicuous spots on the face cost signal quality. Active radio sensing let the team move the sensors back to the ears, but left it with a substantial electronics problem. Wilson says Abra was tethered to an $80,000 vector network analyzer. The next prototype, Bronzor, fit the sensing electronics inside an earcup. An over-ear design was a practical first choice: compared with an earbud, it offered more room and a less punishing power budget. [Wilson’s account and prototype photos](https://www.tacit.ai/journal/chasing-silent-speech)

![Sensing electronics inside a Bronzor prototype earcup](imgs/tacit-silent-speech/bronzor.jpg)

*Bronzor, also from Tacit’s journal. Fitting the electronics into an earcup and decoding speech while someone walks are separate milestones.*

## What ten words can tell you

On New Year’s Eve 2023, the prototype attempted random sequences drawn from ten words. The team reported a 25% word error rate. By mid-January 2024 that had fallen to 5% on the ten-word task, with a result below 10% on a separate 60-word benchmark. Those are [historical prototype results](https://www.tacit.ai/journal/chasing-silent-speech). Word error rate counts substitutions, deletions and insertions against the number of words in the reference. A 5% result on a ten-word vocabulary does **not** establish 95% accuracy for unrestricted dictation on the Founder Edition.

Here is the test I would like to see: ask a first-time wearer on a train to mouth “Move Thursday to three fifteen; don’t send it to Lynn” while turning to look out the window. Time the task until the time, name and negation are all correct and the message is ready to send. That is a proposed test, not a scene from the demo. I found no independent result for comparable open-vocabulary use of the Founder Edition in the launch materials, or a validation of Mandarin dictation.

## Out of earshot is not the same as on-device

Someone in the next seat cannot overhear an unvoiced prompt. Where the radio data becomes text, how long it is kept and which AI service receives the prompt are different questions. Tacit’s [current privacy policy](https://www.tacit.ai/privacy) covers the website and reservations, not the headphones or companion app. The [FAQ](https://www.tacit.ai/faq) promises separate terms before shipment. Silence alone is no evidence of on-device processing.

Tacit [says it has raised $93.5 million](https://www.prnewswire.com/news-releases/tacit-launches-the-worlds-first-platform-for-silent-speech-302953394.html). Its [Founder Edition listing](https://www.tacit.ai/headphones) and [FAQ](https://www.tacit.ai/faq) describe a $499 product with a refundable $99 deposit credited toward the price. An iPhone and Mac app is planned at launch. The company estimates shipping to the continental United States starting in fall 2027, subject to FCC equipment authorization. What can be assessed today is an engineering path and a reservation offer. Whether the device can replace a keyboard depends on how quickly a wearer can compose, correct and confidently send that message.
