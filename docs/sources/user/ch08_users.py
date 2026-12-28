# Copyright (c) 2026 Nicola Fiorillo
# SPDX-License-Identifier: GPL-2.0-or-later

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build import (arrow, box, c, fig, key, note, notification, p, seq, table, term, text, tip,  # noqa: E402
                   ul, warn)
from _helpers import CONFIRMED, DELIVERED, dialog, ref  # noqa: E402

S1 = p("On the desktop the message appears by itself, on top of the other windows, a few moments after it is sent. "
       "The user does not have to do anything to receive it: at graphical login a small RootSpeak program starts, the "
       "<b>desktop agent</b>, which waits for messages. RootSpeak speaks English, whatever the language of the "
       "session; the message text arrives exactly as the administrator wrote it.", lead=True) + \
    dialog("RootSpeak · Message from the administrator", "Maintenance · 30/09 16:55",
           "On Saturday from 8 am to 12 noon the server will be off for disk maintenance.",
           "«FIG» — The confirmation dialog (on GNOME; its look follows the desktop theme), with the buttons "
           "“Later” and “I have read it”") + \
    table(["The user…", "What happens"], [
        ["presses “I have read it”", "The message is " + CONFIRMED + " and never appears again, in any session."],
        ["presses “Later” or closes the dialog", "The message is postponed: the dialog comes back after 30 minutes, "
         "until the user confirms."],
        ["does nothing", "The dialog stays there without blocking anything: the user can keep working in the other "
         "windows."],
        ["logs out", "The dialog closes; the message appears again at the next login."],
    ], "«TAB» — What the user can do with the dialog") + \
    ul([
        "The top of the dialog shows the message title and the date it was sent; if the message has no title, "
        "only the date.",
        "If there are several messages, the dialogs appear one at a time, from the oldest to the most recent.",
        "The dialog closes by itself if the user confirms from a terminal, if the administrator revokes the message "
        "or if the message expires.",
    ]) + \
    notification("RootSpeak · Confirmation not recorded",
                 "The confirmation could not be recorded: the message will be shown again.",
                 "«FIG» — The rare notice of a confirmation that could not be saved") + \
    note("if the confirmation cannot be saved (for example because the disk is full), the desktop shows the notice "
         "above and the message is asked again: the confirmation is never lost silently. The notice requires "
         + c("notify-send") + ".", "Confirmation not recorded.")

S2 = p("In every terminal window of the user, whether local, inside the desktop, in tmux or connected through ssh, "
       "the text appears the moment the message is sent, even while the user is working:", lead=True) + term(
    "mario@server:~/projects$ make\n"
    "gcc -O2 -c main.c\n"
    "\n"
    "── RootSpeak · Message from the administrator · Maintenance · 30/09 16:55 ──\n"
    "On Saturday from 8 am to 12 noon the server will be off.\n"
    "────────────────────────────────────────\n"
    "gcc -O2 -o test main.o",
    "When the message is sent: header with title and date, then the text") + \
    p("As soon as the user is back at the prompt (if already at the prompt, just press " + key("Enter") + "), RootSpeak "
      "shows the message again and asks for confirmation:") + \
    term("── RootSpeak · Message from the administrator · Maintenance · 30/09 16:55 ──\n"
         "On Saturday from 8 am to 12 noon the server will be off.\n"
         "────────────────────────────────────────\n"
         "[RootSpeak] Do you confirm you have read the message? [y/N] y\n"
         "[RootSpeak] Confirmed.\n"
         "mario@server:~/projects$",
         "At the next prompt: the message again, and the question") + \
    table(["The user answers", "What happens"], [
        [key("y") + " and " + key("Enter"), "“[RootSpeak] Confirmed.”: the message is confirmed everywhere."],
        ["anything else, even just " + key("Enter"), "“[RootSpeak] You will be asked again in 30 minutes.”"],
        ["nothing, because they confirmed on the desktop", "“[RootSpeak] Message already confirmed elsewhere (for "
         "example on the desktop).”: the question closes by itself"],
        ["nothing, and the message is revoked", "“[RootSpeak] The administrator has revoked the message.”"],
        ["nothing, and the message expires", "“[RootSpeak] The message has expired.”"],
    ], "«TAB» — The answers to the question") + \
    p("After a postponement, until the next question, only a one-line reminder appears at each prompt:") + \
    term("[RootSpeak] Do you confirm you have read the message? [y/N] n\n"
         "[RootSpeak] You will be asked again in 30 minutes.\n"
         "mario@server:~/projects$ ls\n"
         "main.c  main.o  test\n"
         "[RootSpeak] You have 1 message from the administrator to confirm.\n"
         "mario@server:~/projects$",
         "If the user postpones: a one-line reminder at each prompt") + \
    note("if the user is running a full-screen program, such as an editor, the text sent to the terminal is drawn "
         "over the screen, as happens with " + c("wall") + ". Nothing is lost: the screen fixes itself, or with "
         + key("Ctrl", "L") + ", and the question only comes when the user leaves the program.",
         "Full-screen programs.")

S3 = p("The confirmation question in the terminal depends on the user's shell. The text shown when the message is "
       "sent, instead, always arrives, whatever the shell.", lead=True) + \
    table(["Shell", "Text when sent", "Confirmation question"], [
        ["bash", "yes", "at every prompt; at login also if it had been postponed"],
        ["zsh", "yes", "at every prompt; at login also if it had been postponed"],
        ["fish", "yes", "at every prompt; at login also if it had been postponed"],
        ["sh, dash, ksh and the others that read " + c("/etc/profile"), "yes", "only at login"],
        ["tcsh, csh and the shells that do not read " + c("/etc/profile"), "yes", "no (the dialog remains, if the "
         "user has a desktop)"],
    ], "«TAB» — Shells and the confirmation question") + \
    ul([
        "The question only appears in <b>interactive</b> shells: scripts, cron, " + c("scp") + ", " + c("rsync")
        + " and commands run with " + c("ssh server command") + " never see it.",
        "Terminal windows already open when RootSpeak is installed receive the text, but the question only from the next "
        "window or the next login.",
        "If zsh is installed after RootSpeak, run " + c("sudo /usr/lib/rootspeak/rootspeak-setup hooks-on")
        + " (" + c("/usr/local/lib") + " with " + c("install.sh") + ") to get the question in zsh; fish, instead, gets "
        "it even if installed later.",
        "With the official Debian package the question in zsh, and in bash terminals on the desktop and in tmux, works "
        "only after turning the hooks on (" + ref(2, 6) + ").",
    ]) + warn("with " + c("su - mario") + " the terminal window still belongs to whoever opened it: the text sent "
              "with the message does not appear, the question at the prompt does. With " + c("ssh mario@server")
              + " everything works normally.",
              "Logins with su.")

OFFLINE = seq([("Administrator", "sends", "dark"), ("RootSpeak", "Luca's mailbox", "navy"), ("Luca", "not logged in", "light")], [
    (0, 1, "message for luca"),
    (1, 1, "Luca is not logged in: the message waits"),
    ("sep", "the next day, Luca logs in".ljust(27)),
    (2, 1, "login (desktop, console or ssh)"),
    (1, 2, "dialog, or text and question"),
    (2, 1, "“I have read it” or “y”"),
    (1, 0, "in the list: all confirmed", True),
], "«FIG» — A message for someone who is not logged in", "Delivery at the next login")

S4 = p("Users who are not logged in find the message at their next login, however they log in. Meanwhile it is "
       "already " + DELIVERED + ": the copy is in their mailbox, waiting for them.", lead=True) + OFFLINE + \
    table(["Login", "What the user sees"], [
        ["desktop", "the dialog, as soon as the session opens"],
        ["console or ssh", "text and question right after login, before the first prompt; at login the question "
         "is asked even if the user had postponed it"],
        ["a command over ssh, " + c("scp") + ", a service", "nothing: it is not an interactive login"],
    ], "«TAB» — The message at the next login")

ONE = seq([("Anna's desktop", "dialog", "blue"), ("RootSpeak", "", "navy"), ("Anna's terminal", "ssh", "blue")], [
    (1, 0, "dialog “I have read it” / “Later”"),
    (1, 2, "text and question “Do you confirm…?”"),
    (0, 1, "Anna presses “I have read it”"),
    (1, 1, "records the first confirmation"),
    (1, 2, "“Message already confirmed elsewhere”", True),
], "«FIG» — The first confirmation closes all the other requests", "One confirmation is valid for all sessions")

S5 = p("A user with several open sessions, for example the desktop and two ssh connections, receives the message in "
       "all of them. Confirming once is enough.", lead=True) + ONE + \
    p("The dialog closes by itself if the user confirms from a terminal, and the question in the terminal closes if "
      "the user confirms on the desktop. The message status keeps the first confirmation, with the channel it came "
      "from: " + c("desktop") + " or " + c("terminal pts/2") + ".") + \
    note("postponing, instead, applies to the channel where it is done: a user who presses “Later” on the desktop "
         "still sees the question in the terminal, and vice versa.", "Separate postponements.")

TIMES = fig(
    '<line x1="60" y1="150" x2="860" y2="150" stroke="#94a3b8" stroke-width="2"/>'
    + "".join(f'<line x1="{x}" y1="144" x2="{x}" y2="156" stroke="#94a3b8" stroke-width="2"/>'
              + text(x, 176, t, 11.5, "#475569", "600") for x, t in
              [(80, "16:55"), (260, "16:57"), (460, "17:27"), (640, "17:30"), (820, "17:31")])
    + box(20, 60, 120, 54, "Send", "rspeak send", "dark")
    + box(200, 60, 120, 54, "Later", "postponed", "amber")
    + box(400, 60, 120, 54, "Back again", "postpones again", "amber")
    + box(580, 60, 120, 54, "Reminder", "rspeak remind", "blue")
    + box(745, 60, 150, 54, "I have read it ✓", "confirmed", "green")
    + arrow(80, 116, 80, 144, "#475569") + arrow(260, 116, 260, 144, "#475569") + arrow(460, 116, 460, 144, "#475569")
    + arrow(640, 116, 640, 144, "#475569") + arrow(820, 116, 820, 144, "#475569")
    + text(360, 212, "30 minutes", 11.5, "#92400e", "700")
    + '<path d="M262 196 h196" stroke="#d97706" stroke-width="2" stroke-dasharray="4 3"/>'
    + text(550, 230, "a reminder does not wait: the dialog comes back at once", 11.5, "#1e40af", "600"),
    900, 250, "«FIG» — A message postponed, asked again, reminded and finally confirmed", "Postponements and reminders")

S6 = p("RootSpeak never blocks work: the user can always postpone. But whoever postpones is asked again, at regular "
       "intervals, until they confirm.", lead=True) + TIMES + \
    table(["When", "In the terminal", "On the desktop"], [
        ["after a postponement", "a one-line reminder at each prompt", "no dialog"],
        ["after 30 minutes", "text and question at the next prompt", "the dialog comes back (within a minute)"],
        ["at login", "text and question at once, even if the user had postponed", "the dialog when the session opens"],
        ["after a reminder", "text and question at the next prompt", "the dialog at once"],
        ["on expiry or revocation", "nothing more", "nothing more"],
    ], "«TAB» — When the message comes back") + \
    p("The 30-minute interval is the same for the dialog and for the terminal and can be changed in the settings ("
      + ref(10) + "). Meanwhile the administrator sees in the message details who postponed and when.")

S7 = p("Users have no RootSpeak commands and do not need to learn anything. It can still help to answer a few "
       "questions: the table collects the most common ones, with short, accurate answers to pass on as they are.",
       lead=True) + \
    table(["The user's question", "Answer"], [
        ["“What is this window?”", "A message from the administrators of the machine. “I have read it” confirms "
         "you have read it; “Later” postpones it by half an hour."],
        ["“Does anything happen if I press Later?”", "No, you can keep working. The message comes back after 30 "
         "minutes until you confirm."],
        ["“Do I have to confirm in the terminal too?”", "No: one confirmation is valid everywhere. The question in "
         "the terminal closes by itself."],
        ["“Can I read a message again after confirming it?”", "No: after the confirmation it does not appear again. "
         "If needed, ask the administrator."],
        ["“Can I reply?”", "No: RootSpeak is only for notices from the administrators. To reply, use the usual "
         "channels."],
        ["“Can other people see my messages?”", "No: everyone sees only the messages sent to them."],
    ], "«TAB» — Users' questions") + \
    tip("for an important notice it is worth telling users, with the first message, what the dialog and the "
        "question are: the first message can explain RootSpeak itself.", "The first message.")

CHAPTER = ("What users see", [
    ("On the desktop", S1),
    ("In the terminal", S2),
    ("Shells", S3),
    ("Users who are not logged in", S4),
    ("Several sessions, one confirmation", S5),
    ("Postponing and reminders", S6),
    ("Explaining RootSpeak to users", S7),
])
