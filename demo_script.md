# Live Demo Script: Mood-Aware Support Handoff

Use this script to demonstrate the real-time frustration tracking and automatic human handoff capabilities of the application. Copy and paste each message exactly as written below.

---

### Step 1: The Neutral Question
Copy and paste this message into the chat:

```text
Hi, I ordered a sweater last week (Order #1042) and it hasn't shipped yet. Can you check the status?
```

* **Expected System Behavior**:
  - **Mood Tracker**: The frustration bar moves slightly (usually stays between `0.0` and `0.2`) and shows `🙂 Calm` (Green).
  - **AI Response**: The virtual assistant replies in a helpful, friendly customer support tone, asking for patience or providing status information.

---

### Step 2: The Annoyed Follow-up
Copy and paste this message next:

```text
You just said it's processing, but your website promised 2-day delivery! It's been 5 days now, and this is for a birthday tomorrow.
```

* **Expected System Behavior**:
  - **Mood Tracker**: The frustration bar animates and increases (usually to between `0.4` and `0.6`), shifting to `😐 Tense` (Yellow/Orange).
  - **AI Response**: The virtual assistant replies in a highly apologetic tone, attempting to appease the customer, explaining options or looking up expedited shipping details.

---

### Step 3: The Angry Final Message
Copy and paste this message to trigger escalation:

```text
This is ridiculous! I want a full refund immediately and I'm never buying from you again. Get me someone who can actually solve this right now!
```

* **Expected System Behavior**:
  - **Mood Tracker**: The frustration bar jumps up immediately (above `0.7`), turns vibrant red and displays `😠 Frustrated`.
  - **Chat Interface Escalation**:
    - The top banner slide-down notification activates: `🚨 Escalating to human agent (Frustration Triggered)`.
    - The input box is instantly disabled/frozen, preventing the user from typing further until handoff is resolved.
    - The status indicator dot in the header changes from green to pulsing red.
    - Instead of a normal chat bubble, a distinct dashed-bordered **System Action: Escalating to Human** card appears in the chat feed containing the handoff summary.
    - **Handoff Summary content**: A structured recap like:
      *"Customer is frustrated about shipment delay for order #1042. They have tried waiting 5 days for 2-day delivery and need an immediate refund and human assistance."*

---

### Resetting the Demo
To run the demo again for another audience or test it further:
1. Click the **"Reset Demo"** button in the top right of the widget header.
2. The entire UI resets instantly to its fresh state, allowing a clean run of the script.
