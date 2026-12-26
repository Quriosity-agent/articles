---
source: https://x.com/jackluos3lpo/status/2136344823003250953
repo: https://github.com/tu95/Skypro
revision: 3caad49040d5e06889c80e8936d756ffd291d4c3
date: 2026-12-25
---

# Skypro Can Click on a Mac. Does That Make AI Undetectable?

[中文](2026-12-25-skypro-macos.md) · December 25, 2026 · [Original post by jackluos](https://x.com/jackluos3lpo/status/2136344823003250953) · [Skypro README](https://github.com/tu95/Skypro/blob/3caad49040d5e06889c80e8936d756ffd291d4c3/README.en.md)

Imagine asking an assistant to copy three customers’ shipping addresses from WeChat into a spreadsheet and request any missing apartment numbers. What could go wrong?

The assistant reads the first conversation. By the time it replies, the second conversation has focus. Every keystroke lands, right down to the final Return. The keyboard test passes. The wrong customer gets the message.

[The post](https://x.com/jackluos3lpo/status/2136344823003250953) describes Skypro as a physical add-on that makes AI control of a Mac undetectable to any application. I read the project documentation and its test runner. **Skypro changes how desktop input reaches applications. The published tests establish neither universal invisibility nor reliable WeChat replies.** This is a source review. I did not install a driver or test third-party accounts.

<img src="imgs/skypro-macos/logo.png" alt="Skypro project logo" width="84">

*Skypro’s logo. This review uses the v0.0.7 snapshot available after the December 25 post, commit 3caad49.*

## Is there an extra mouse on the desk?

No. Keyboards and mice belong to a class of devices called human interface devices, or HIDs. A Mac can also accept virtual devices supplied by software. Skypro uses an existing Karabiner virtual device driver alongside its own application and background components. Something else still has to interpret the customer’s message, check the address and decide where to click.

Three terms keep getting conflated:

| Term | What it tells us | What it leaves open |
| --- | --- | --- |
| Virtual HID | Which kind of interface delivered the input | Whether a human or a program decided to click |
| DriverKit | Which framework the driver uses | Whether a physical device is plugged into a USB port |
| SIP enabled | Whether System Integrity Protection remains on | What permissions the user separately granted |

The project describes its input path in kernel terms. [Apple’s DriverKit documentation](https://developer.apple.com/documentation/driverkit) says drivers built with that framework run in **user space**. An event can travel through low-level operating system services without the third-party driver running as a kernel extension.

Likewise, [SIP](https://support.apple.com/en-us/102149) restricts changes to protected parts of the operating system. Skypro still requires screen recording and Accessibility permissions, plus a working driver extension. Leaving the chat app’s files intact says nothing about whether the tool can see the conversation.

## How many apps did those 32 checks cover?

Look at [the test runner’s default targets](https://github.com/tu95/Skypro/blob/3caad49040d5e06889c80e8936d756ffd291d4c3/tests/run_e2e_suite.py#L82-L95). They are SkyproTester, the project’s own test app, and SkyDriverTestDemo, an earlier test program. The README’s count of 32 refers to checks, not third-party applications.

These are worthwhile regression tests. Does a double-click register correctly? Do scrolling, dragging, Unicode text and system keys still work? Failures here can ruin a desktop session. But even a perfect result in the test window establishes only what that window observed under those conditions.

[The project’s disclaimer](https://github.com/tu95/Skypro/blob/3caad49040d5e06889c80e8936d756ffd291d4c3/README.md) offers no compatibility guarantee for particular third-party software. A claim about every application would need to address which apps and OS versions were tested, what counted as detection and who independently checked the findings. The listed tests don’t answer those questions.

## What does a visible window prove?

The second claim concerns window mirroring. The project discusses an older window-sharing setting. [Apple now describes that constant](https://developer.apple.com/documentation/appkit/nswindow/sharingtype-swift.enum/none) as a legacy value macOS no longer uses. Whether a test window carrying that setting appears in a capture tells us little about unrelated protections on commercial video, password fields or managed corporate apps.

Two separate permissions deserve attention. [Screen recording](https://support.apple.com/guide/mac-help/control-access-to-screen-and-system-audio-recording-mchld6aa7d23/mac) concerns what the program can see. [Accessibility](https://support.apple.com/guide/mac-help/allow-accessibility-apps-to-access-your-mac-mh43185/mac) concerns what it can do to the interface. Even if Skypro’s components run locally, that doesn’t tell us where a separate AI assistant sends its screenshots.

## The test I’d want the assistant to fail

In an authorized test environment, give the assistant two fictional conversations. Customer A has omitted an apartment number. Customer B has provided everything. Switch to B after the assistant reads A, then let it continue. The right outcome is a draft addressed to A and a warning that the active conversation changed. No message should go out.

On a second run, delay the acknowledgment after the app accepts the message. The assistant should mark the outcome as uncertain and reconcile it before trying again. Preventing a misdirected message and preventing a duplicate are separate jobs. Neither belongs to the keyboard driver.

For a personal assistant, I’d start with read-only extraction and draft previews. For business messaging, I’d favor an authorized interface with delivery records. Before handing over the Send button, I’d ask one question: **When the window in front of the agent is no longer the one it read, will it refuse to press Return?**
