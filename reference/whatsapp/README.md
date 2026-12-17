# Real Vcents WhatsApp screenshots (reference)

These are genuine iPhone screenshots of the real **Vcents Pay** WhatsApp business chat
(November 2026), in light and dark mode. Use them to **match the real WhatsApp UI** when you
build the WhatsApp phone, chat bubbles, buttons and customer cards in the overlays.
They are reference images only: don't paste them into a reel as-is.

All screenshots are 1179x2556 (iPhone, about 3x of 393x852 pt).

**Privacy:** because this repo is public, customer names and one bank-account detail have been
covered with solid boxes. "Vcents Pay", "Test Number - Vcents", "Vince Tutoring" and
"Vince Test Account" are Vcents' own / test account labels and are left as they are.

## What the UI looks like (common to all)
- **Header:** back chevron with unread count, round Vcents avatar (pale mint circle with the green
  Vcents mark), bold title "Vcents Pay"; light bar in light mode, near-black bar in dark mode.
- **Wallpaper:** cream/beige doodle pattern in light mode, near-black doodle pattern in dark mode.
- **User bubbles (right):** pale green in light mode, dark green in dark mode, with the time and
  blue double ticks at the bottom right.
- **Vcents bubbles (left):** white in light mode, dark grey in dark mode. Replies that quote an
  earlier message show a small quoted block with a coloured left bar and "Vcents Pay" as the quoted sender.
- **Timestamps:** small grey "HH:MM" at the bottom right of each bubble.
- **Buttons:** reply buttons sit as separate white (light) / dark grey (dark) rounded rows under the
  bubble, the full bubble width, with a small icon and coloured label text (e.g. "Send to ...",
  "Edit note", "Issue invoice", "Review & select").
- **List messages:** a button row with a small list icon ("Choose a field") opens a full-screen sheet
  with a title and an X, one option per row separated by thin lines, and "Tap an item to select it".
- **Flows:** WhatsApp Flow screens open as a sheet with "Cancel", a centred title, checkbox/radio
  lists and a rounded "Apply" button, with "Managed by Vcents Pay. Learn more" at the bottom.
- **Input bar:** "+", sticker, camera and green mic button.
- **Receipt cards:** payment confirmations arrive as a dark receipt image inside the chat.

## Files
| File | Mode | What it shows |
|---|---|---|
| `01-light-charge-request-link-and-forward-buttons.png` | Light | User asks Vcents to request a payment. Vcents replies with a **link preview card** ("Stripe Checkout", v-cents.com) and the payment message with the pay link, then "Forward that to your customer to get paid - or I can:" followed by stacked reply buttons ("Send to ...", "Edit note", "Issue invoice"). Ends with a "What would help?" button menu. |
| `02-light-who-owes-me-outstanding-summary-menu.png` | Light | Main menu buttons ("Request money", "Outstanding", "Dashboard"), user asks "Who owes me?", and the **"who owes me" outstanding summary**: "Outstanding: GBP £43.00" plus one line per customer. Also a quoted reply and a "Review & select" button. |
| `03-light-payment-reminder-sent-outstanding-list.png` | Light | Reminder flow: button menu, quoted selection, "Payment reminder sent to ... for £50.00", user asks "Who still owes me?", then the full outstanding list (8 customers) with amounts. |
| `04-light-payment-received-receipt-card.png` | Light | "1 unread message" divider and a **payment received receipt card** (dark receipt image: Vcents logo, "Payment received", green PAID pill, date, amount, FROM/TO, "Pay via WhatsApp on wa.me/vcents" button, REF), followed by "Received £9.70 from ..." and buttons "Issue invoice", "Check balance", "Dashboard". |
| `05-light-marked-as-paid-summary.png` | Light | Chat titled "Test Number - Vcents": quoted messages, a question from Vcents, a pending-requests note with "Review & select", and the **marked-as-paid summary** "1 paid - £10.00 received." with "Resend receipts" and "Undo 1 paid" buttons. |
| `06-light-invoice-issued-pdf-document.png` | Light | Invoice flow: quoted "Review invoice" card, "Invoice ... issued for £10.00. Which format would you like?" with "PDF" / "Image" buttons, and the **PDF document bubble** (red PDF icon, file name, "50 KB · pdf"). |
| `07-light-list-message-button.png` | Light | Editing a customer's details: reply buttons ("Phone", "Name", "Billing details"), quoted replies, and a **list-message button** ("Choose a field"). |
| `08-light-list-picker-sheet.png` | Light | The **list picker sheet** opened from a list message: title "Choose a field", X to close, rows (full name, address line, city, postcode, country, registration number, VAT number, email). |
| `09-light-pending-invoices-flow-reminder-options.png` | Light | **WhatsApp Flow** "Pending invoices": checkbox list of invoices with reference, date and status, radio options ("Send a reminder", "Get payment link", "Mark as paid", "Cancel / void", "Issue new invoices"), "Apply" button, "Managed by Vcents Pay". |
| `10-dark-charge-request-link-and-buttons.png` | Dark | Dark-mode charge request: link preview card, pay-link message, stacked buttons ("Send to ...", "Add note", "Issue invoice"), quoted reply, and a "Pick client" button. |
| `11-dark-who-owes-me-outstanding-summary.png` | Dark | Dark mode: quoted "Review invoice" card with "Edit in form" button, invoice-edit buttons, "Who owes me?" and the dark **outstanding summary** list with "Review & select". |
| `12-dark-payment-received-receipt-card.png` | Dark | Dark-mode **payment received receipt card** and "Received £2.00 from ..." with "Issue invoice", "Check balance", "Dashboard" buttons. The message above explains Open Banking via Fena (bank detail redacted). |
| `13-dark-pending-invoices-flow.png` | Dark | Dark-mode **Pending invoices Flow** with six invoices, action options, "Apply" and the "Managed by Vcents Pay" footer. |
