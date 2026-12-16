# Skydive in Codex: Why Can an AI Find the Right Button and Still Click the Wrong One?

[中文](2026-12-15-codex-skydive.md) · [Original analysis by gaocegege](https://gaocegege.com/Blog/genai/codex-skydive) · [OpenAI announcement](https://openai.com/index/meet-skydive/) · December 15, 2026

Your edit timeline is on the main display and the media bin is on the second. You ask an assistant to drag in a shot. Just as it finds the clip, you move the bin to the main display. Coordinates that were right 200 milliseconds ago might now point to a different take.

It’s a hypothetical, but it captures a real desktop problem. **The screen can change between identifying the right thing and acting on it.** As actions arrive faster, it matters more to know which view of the desktop each one refers to.

[OpenAI confirms](https://openai.com/index/meet-skydive/) that Skydive receives a live desktop feed while actions run. The process boundaries, display composition, timing and input handling below come from [gaocegege’s static analysis of a macOS client build](https://gaocegege.com/Blog/genai/codex-skydive). That analysis offers an engineering explanation, not a public interface contract. I didn’t trace live traffic or benchmark the client.

## Watch while acting

In a screenshot loop, an assistant opens a menu, waits for the desktop to settle and requests another image to see whether the menu appeared. Wait too little and the next image still shows the old page. Wait too long and every click pays the penalty. With a live feed, the model can keep watching as the menu unfolds, the list scrolls or a dialog appears.

![A sequence of screenshot requests above a session with continuous media and returning actions](imgs/codex-skydive/skydive-webrtc-vs-http.png)

*Figure 1. Two transport patterns, illustrated by gaocegege. Encoding, transit, inference and execution still take time.*

In the author’s account, WebRTC carries audio and video, while commands and results travel over a data channel in the same session. Capture timestamps link a returned instruction to the view that informed it. If a menu opens immediately but the pointer waits half a second, where did the time go? The frame might have queued before transmission, the model might still be deciding, or the command might already be waiting on the Mac. A token generation rate won’t tell those cases apart.

## Who does what on the Mac?

![The host app provides the entry point, a shortcut helper wakes the app and a native engine handles the live session](imgs/codex-skydive/skydive-topology.png)

*Figure 2. The process layout as reconstructed by gaocegege. A shortcut can summon an interface before a live session is ready.*

The author describes a host that owns configuration and the entry point, a small helper that listens for the shortcut and a native app that handles capture, connections and interaction. This separates time to first frame from delays during a session. Preparing a connection early might improve the first response. It won’t make a video editor finish loading its thumbnails any sooner.

## Three ways a click can go stale

**A different display.** In the layout described in the post, the display under the pointer gets the large, detailed view. Other screens appear as thumbnails. When the detailed view switches screens, the same coordinates acquire a different meaning. The client advances a layout version and rejects input tied to the previous one.

**A window moves.** Dragging a window within one display need not trigger a display switch. That distinction matters in the opening example. The accessibility tree (AX) can supply labels and relationships between controls, and the client can send only the changes. But the contents of a panel can change while its label stays the same. Check the source filename before dragging and the resulting clip on the timeline afterward.

**A person intervenes.** Two cursors make it easier to see who is moving. A text field still has only one focus. The author describes an interruption path that releases keys and mouse buttons held by the assistant, signals the other end to cancel pending actions and lets it plan again from the updated screen.

![When a person intervenes, the client releases held inputs and signals the other side to discard stale actions before replanning](imgs/codex-skydive/skydive-shared-control.png)

*Figure 3. Shared control as illustrated by gaocegege. All three diagrams are reproduced unchanged from the [original post](https://gaocegege.com/Blog/genai/codex-skydive) under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). Labels are in Chinese.*

**To end the task, select Stop.** [OpenAI’s guide](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) warns that moving the mouse or typing may pause only some actions. Skydive can resume when you stop moving. Pressing Esc twice in one second is another option, but use Stop when a text cursor is blinking to avoid clearing a draft. Check which changes have already taken effect.

## A test for an editing desk

The [official guide](https://help.openai.com/en/articles/20001745-using-skydive-on-your-mac) specifies macOS 26 or later. Viewing the screen and acting on it require separate permissions. Typed requests don’t require microphone access. These details concern Skydive; they don’t describe every browser tool available in Codex.

I’d use a duplicate project and two takes whose filenames differ by one digit. First ask the assistant to point out the right take without acting. Next have it locate the clip across two displays and drop it into an empty timeline. Finally intervene as it prepares to drag and select Stop. Record the source filename, destination track and any activity after stopping. This is a proposed acceptance test, not a report of a completed run.

An assistant that takes an extra second to confirm a changed target is preferable to one that puts the wrong take into the final cut at speed.
